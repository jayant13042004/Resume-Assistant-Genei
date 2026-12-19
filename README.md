# Resume Genie

Vanilla HTML/CSS/JavaScript frontend and FastAPI + LangChain backend.

## Structure
- `frontend/`: static website. Copy your logo to `frontend/assets/Logo.png`.
- `backend/`: API, PDF extraction and model chains.

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and add your real API keys, then:
```bash
uvicorn main:app --reload --port 8000
```

### Frontend
In another terminal:
```bash
cd frontend
python -m http.server 5500
```
Open http://localhost:5500. API docs: http://localhost:8000/docs.

## Deploy

**Render backend:** create a Web Service from GitHub. Root directory: `backend`. Build command: `pip install -r requirements.txt`. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`. Add `GOOGLE_API_KEY`, `GROQ_API_KEY`, and `FRONTEND_ORIGINS` environment variables.

**Vercel frontend:** import the repository, set Root Directory to `frontend`, Framework Preset to Other, Build Command blank, Output Directory `.`. Change `API_BASE` in `frontend/script.js` to your Render URL.

## Notes
- Uploaded resumes are processed for each request and not stored persistently by this app.
- Scanned PDFs need OCR; OCR is not included.
- Confirm the Gemini model IDs are available to your Google AI API account.
- Career chatbot fallbacks are configured. If a provider fails after streaming has started, switching providers mid-response is not reliable.
