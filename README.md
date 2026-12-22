# AI Customer Support Assistant
Ankit Gupta | FastAPI, Streamlit, Gemini, FAISS, SQLite

Local portfolio prototype: semantic FAQ retrieval, grounded generation, rule-based classification, automatic escalation, ticket CRUD and dashboard. The sample FAQ is not official company policy. Chat history is session-only. Tickets persist locally.

## Windows PowerShell
Extract ZIP and open this folder in VS Code.
```
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit .env with a valid Gemini key and available model. Never commit it.
Terminal 1: `.\.venv\Scripts\python.exe -m uvicorn main:app --reload`
Terminal 2: `.\.venv\Scripts\python.exe -m streamlit run app.py`
Open http://localhost:8501 or API docs http://127.0.0.1:8000/docs.
First AI request may download embedding weights. If Gemini fails, a fallback ticket is created.

## Tests
`.\.venv\Scripts\python.exe -m pytest tests -v`
Tests mock Gemini; live generation requires manual testing.

## Docker
With Docker Desktop running and .env configured: `docker compose up --build`.

## Limitations
Local demo only; no authentication, rate limiting, duplicate prevention or production security. Do not expose publicly or enter real customer data. English-oriented retrieval and threshold require evaluation. Dependency versions are unpinned. Docker and live Gemini need verification. Use a fresh database; this final schema does not migrate older databases.
