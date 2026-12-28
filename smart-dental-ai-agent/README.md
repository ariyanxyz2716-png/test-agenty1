# Smart Dental AI Agent (Phase 1, backend core)

## Run
    cd backend
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    export API_KEY="choose-a-long-random-value"          # PowerShell: $env:API_KEY="..."
    uvicorn app.main:app --reload
Send the key in the `x-api-key` header. Try it with curl:

    curl -H "x-api-key: $API_KEY" http://127.0.0.1:8000/leads

Test with `python -m pytest`. `.env.example` lists the variables; it is not loaded automatically.

## Scoring
Points found / points applicable x 100. Unknown signals earn nothing.
Without a website, website-only factors are excluded. Only one booking problem counts.

## Status
Working: lead create/list, SQLite storage, scoring, duplicate flagging, API key check.
Not built: web dashboard, full Android app (only a lead list so far), clinic discovery, website and booking audit,
Gemini, Google Sheets, email approval/sending, scheduler, exports, user roles.

## Android APK
Push to GitHub, open Actions > Build, and download `smart-dental-debug-apk`.
In the app use http://YOUR-PC-IP:8000, and start the backend with `--host 0.0.0.0`
on a trusted Wi-Fi only (debug builds send the key over plain HTTP).
