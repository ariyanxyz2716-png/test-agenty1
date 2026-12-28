import json, os, secrets, sqlite3
from contextlib import closing
from typing import Literal, Optional
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from . import dedupe, scoring


class Lead(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    country: Literal["US", "UK", "CA"]
    city: str = Field(min_length=1, max_length=100)
    source: str = Field(min_length=1, description="Where this record came from")
    address: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    signals: dict[str, Optional[bool]] = {}


def auth(x_api_key: str = Header(default="")):
    expected = os.getenv("API_KEY", "")
    if not expected or not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid or unconfigured API key")


app = FastAPI(title="Smart Dental AI Agent", dependencies=[Depends(auth)])


def db():
    con = sqlite3.connect(os.getenv("DB_PATH", "leads.db"))
    con.execute("CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, data TEXT NOT NULL,"
                " created TEXT DEFAULT CURRENT_TIMESTAMP)")
    return con


def view(row):
    data = json.loads(row[1])
    return {"id": row[0], "collected_at": row[2], **data, **scoring.score(data["signals"])}


@app.post("/leads", status_code=201)
def create(lead: Lead):
    data = lead.model_dump()
    try:
        scoring.score(data["signals"])
    except ValueError as e:
        raise HTTPException(422, str(e))
    with closing(db()) as con, con:
        found = []
        for i, raw in con.execute("SELECT id, data FROM leads"):
            m = dedupe.matches(data, json.loads(raw))
            if m:
                found.append({"id": i, "matched_on": m})
        new_id = con.execute("INSERT INTO leads(data) VALUES (?)", (json.dumps(data),)).lastrowid
        row = con.execute("SELECT * FROM leads WHERE id=?", (new_id,)).fetchone()
    return {**view(row), "possible_duplicates": found}


@app.get("/leads")
def list_leads(min_score: int = 0, country: Optional[str] = None):
    with closing(db()) as con:
        items = [view(r) for r in con.execute("SELECT * FROM leads")]
    items = [x for x in items if x["score"] >= min_score and country in (None, x["country"])]
    return sorted(items, key=lambda x: -x["score"])
