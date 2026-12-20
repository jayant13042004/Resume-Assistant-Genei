# Resume Genie – AI-Powered Career Intelligence Platform

**Live Demo:** [Resume Genie](https://resume-assistant-genei-frontend.vercel.app/)

Resume Genie is an AI-powered career assistant that helps job seekers evaluate their resumes, understand their compatibility with job descriptions, generate personalized cover letters, and receive contextual career guidance.

Built using **Python, FastAPI, LangChain, Google Gemini, Groq, and Streamlit**, the project combines LLM-powered analysis with PDF processing and real-time response streaming.

The application supports **Bring Your Own Key (BYOK)**, allowing users to select an AI provider and use their own API credentials instead of relying on shared application credentials.

The application provides two interfaces:

- **Web Application:** A frontend built with HTML, CSS, and JavaScript, powered by a FastAPI backend.
- **Streamlit Application:** An alternative Python-based interface available through the root-level `app.py`.

---

## Features

### 1. Resume Scorer

Get an in-depth evaluation of your resume and identify areas that need improvement.

- Overall resume assessment and scoring.
- Analysis of technical and professional skills.
- Evaluation of projects and work experience.
- Identification of strengths and weaknesses.
- Actionable recommendations to improve your resume.
- Suggestions for suitable job roles.

### 2. ATS Compatibility Checker

Evaluate how well your resume aligns with a specific job description.

- Compare resume content against job requirements.
- Identify matching and missing skills.
- Highlight relevant experience and qualifications.
- Identify potential ATS-related weaknesses.
- Generate recommendations to improve job-specific compatibility.

### 3. AI Cover Letter Generator

Generate personalized cover letters using your actual resume information and a target job description.

- Context-aware content generation.
- Alignment with the target role and job requirements.
- Emphasis on relevant skills and experience.
- Personalized professional writing.

### 4. Career Guidance Chatbot

An interactive AI career advisor that understands your resume and provides contextual guidance.

- Resume-aware conversations.
- Career path and role recommendations.
- Skill-gap identification.
- Interview preparation guidance.
- Job search and professional development advice.
- Conversation history support.

### 5. Bring Your Own Key (BYOK)

Users can connect their own AI provider credentials.

- Support for Google Gemini and Groq.
- Provider selection through the web interface.
- User-supplied API credentials for AI requests.
- No dependency on a shared application-level AI API key.

### 6. Multiple Interfaces

Resume Genie supports two ways to interact with the application.

| Interface | Technology | Entry Point |
|---|---|---|
| Web Application | HTML, CSS, JavaScript + FastAPI | `frontend/index.html` |
| Streamlit Application | Streamlit + Python | `app.py` |

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python, JavaScript |
| Backend | FastAPI |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Alternative UI | Streamlit |
| LLM Integration | LangChain |
| AI Providers | Google Gemini, Groq |
| Document Processing | PDF text extraction |
| API Communication | REST APIs, HTTP, Fetch API |
| Response Handling | Streaming HTTP responses |
| Configuration | Python dotenv |
| Deployment | Render, Vercel |

---

## System Architecture

The project supports two application workflows.

### Web Application Architecture

```text
                    USER
                      |
                      v
             HTML / CSS / JavaScript
                      |
                      v
                FastAPI Backend
                      |
              +-------+-------+
              |               |
              v               v
         PDF Processing   API Endpoints
                              |
                              v
                         LangChain
                              |
                     +--------+--------+
                     |                 |
                     v                 v
                Google Gemini        Groq
                     |                 |
                     +--------+--------+
                              |
                              v
                     Generated Response
                              |
                              v
                      Stream to Frontend
```

Users provide their selected provider and API credentials through the web interface. The backend uses these credentials to communicate with the selected AI provider.

### Streamlit Architecture

```text
                    USER
                      |
                      v
              Streamlit Interface
                      |
                      v
               Python Application
                      |
                      v
                 AI Processing
                      |
               +------+------+
               |             |
               v             v
             Gemini         Groq
               |             |
               +------+------+
                      |
                      v
                Display Response
```

---

## Project Structure

```text
resume-genie/
│
├── frontend/
│   ├── assets/
│   │   └── Logo.png
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── app.py
├── README.md
└── .gitignore
```

**Directory overview:**

- `frontend/`: Web application interface and client-side functionality.
- `backend/`: FastAPI application, PDF processing, LLM integration, and API endpoints.
- `app.py`: Alternative Streamlit implementation.
- `.env.example`: Template for configuring environment variables.

---

## Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.10 or later (compatible with project dependencies).
- pip.
- Git.
- A Google Gemini API key or Groq API key for using the corresponding provider.

### 1. Clone the Repository

```bash
git clone https://github.com/jayant13042004/resume-genie.git

cd resume-genie
```

### 2. Configure the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the `backend/` directory.

Copy the contents of `.env.example` and configure the environment variables required by your backend deployment and local setup.

Example:

```env
FRONTEND_ORIGINS=http://localhost:5500
```

AI provider API keys are supplied by users through the web application when using BYOK.

Never commit your actual `.env` file or expose API credentials publicly.

### 4. Start the FastAPI Backend

From the `backend/` directory, execute:

```bash
uvicorn main:app --reload --port 8000
```

The backend will be available at:

- API: `http://localhost:8000`
- Interactive API Documentation: `http://localhost:8000/docs`

### 5. Start the Web Application

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Start the local development server:

```bash
python -m http.server 5500
```

Open the application:

```text
http://localhost:5500
```

Select an AI provider, provide your API key, upload a PDF resume, and start using the available career intelligence tools.

---

## Running the Streamlit Application

If you prefer a Python-based interface, you can use the Streamlit application instead of the HTML frontend.

From the project root:

```bash
pip install -r backend/requirements.txt
```

Configure the environment variables required by the Streamlit implementation.

Run:

```bash
streamlit run app.py
```

Streamlit will provide a local URL, usually:

```text
http://localhost:8501
```

The Streamlit application is an alternative interface; the FastAPI web application does not need to be running for it unless its implementation explicitly calls the backend.

---

## Deployment

The web application is deployed using separate hosting services for the frontend and backend.

### Backend – Render

1. Push the repository to GitHub.
2. Create a new Web Service on [Render](https://render.com/).
3. Connect your GitHub repository.
4. Configure the following settings:

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |

5. Configure the required environment variables, including `FRONTEND_ORIGINS`.
6. Deploy the backend and verify its health endpoint.

### Frontend – Vercel

1. Open [Vercel](https://vercel.com/).
2. Import your GitHub repository.
3. Set the root directory to `frontend`.
4. Select `Other` as the framework preset.
5. Configure the output directory as `.`.
6. Configure the API base URL in `frontend/script.js` to point to your deployed backend.
7. Deploy the application.

Update `FRONTEND_ORIGINS` on Render with your actual Vercel domain.

### Live Application

**Frontend:** [https://resume-assistant-genei-frontend.vercel.app/](https://resume-assistant-genei-frontend.vercel.app/)

---

## Important Notes

- **PDF Support:** The application currently processes text-based PDF resumes. Scanned PDFs requiring OCR are not supported unless OCR is added separately.
- **API Credentials:** Users need a valid Google Gemini or Groq API key to use the corresponding provider.
- **Model Availability:** Model identifiers and availability depend on the provider and the user's API account.
- **Streaming:** The web application streams generated responses to provide incremental output.
- **API Key Handling:** The BYOK workflow uses credentials supplied by the user. Avoid storing API keys persistently or exposing them in logs.
- **Resume Privacy:** The application processes uploaded resumes for individual requests. The current implementation does not provide persistent resume storage. Review hosting and logging configurations before handling sensitive documents publicly.
- **API Limits:** Requests are subject to the rate limits and usage quotas of the selected AI provider.

---

## Future Improvements

Potential areas for further development:

- OCR support for scanned resumes.
- Structured AI-generated reports with visual score breakdowns.
- Resume optimization and rewriting suggestions.
- Export generated cover letters and analysis reports as PDF.
- More advanced ATS keyword and semantic matching.
- Additional LLM provider integrations.
- Automated evaluation of AI-generated responses.
- Improved error handling and observability.

---

## Author

**Jayant Jagtap**

B.Tech – Indian Institute of Technology Hyderabad (IITH)

---

*Resume Genie – Making every job application smarter.*
