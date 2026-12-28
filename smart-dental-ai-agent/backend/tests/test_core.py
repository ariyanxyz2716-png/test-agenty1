from fastapi.testclient import TestClient
from app import dedupe, scoring
from app.main import app


def test_unknown_gets_no_points():
    assert scoring.score({k: None for k in scoring.WEIGHTS})["score"] == 0


def test_maximum_and_overlap():
    assert scoring.score({k: True for k in scoring.WEIGHTS})["score"] == 100
    r = scoring.score({"no_online_booking": True, "broken_booking": True})
    assert list(r["reasons"]) == ["no_online_booking"]


def test_dedupe_normalizes():
    a = {"phone": "+1 (212) 555-0100", "website": "https://www.example.com/a"}
    b = {"phone": "212.555.0100", "website": "example.com"}
    assert dedupe.matches(a, b) == ["website", "phone"]


def test_api(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("API_KEY", "k")
    c, h = TestClient(app), {"x-api-key": "k"}
    lead = {"name": "Demo Dental", "country": "US", "city": "Austin", "source": "test"}
    assert c.get("/leads").status_code == 401
    assert c.post("/leads", json=lead, headers=h).status_code == 201
    second = c.post("/leads", json=lead, headers=h).json()
    assert second["possible_duplicates"][0]["matched_on"] == ["name"]
    assert len(c.get("/leads", headers=h).json()) == 2
    bad = {**lead, "signals": {"typo": True}}
    assert c.post("/leads", json=bad, headers=h).status_code == 422
