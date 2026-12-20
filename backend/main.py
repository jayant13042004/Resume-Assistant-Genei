
import json
import os
import tempfile

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

load_dotenv()

app = FastAPI(title="Resume Genie API")

origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "https://resume-assistant-genei-frontend.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================
# LLM CONFIGURATION
# =========================================

def get_llm(provider: str, api_key: str, temperature: float):
    provider = provider.strip().lower()
    api_key = api_key.strip()

    if not api_key:
        raise HTTPException(400, "Please enter your API key.")

    if provider == "gemini":
        return ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            temperature=temperature,
            google_api_key=api_key,
        )

    if provider == "groq":
        return ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=temperature,
            api_key=api_key,
        )

    raise HTTPException(400, "Unsupported AI provider.")


# =========================================
# RESUME EXTRACTION
# =========================================

async def get_resume(upload: UploadFile):
    if not upload.filename or not upload.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF resume.")

    data = await upload.read()

    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, "Resume must be 10 MB or smaller.")

    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "Invalid PDF file.")

    path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as file:
            file.write(data)
            path = file.name

        documents = PyPDFLoader(path).load()
        text = "\n\n".join(doc.page_content for doc in documents).strip()

        if not text:
            raise HTTPException(
                422,
                "No selectable text found. Scanned PDF OCR is not configured."
            )

        return text

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(400, "Could not read the PDF. Please check the file.")

    finally:
        if path and os.path.exists(path):
            os.remove(path)


# =========================================
# CHAIN HELPERS
# =========================================

def make_chain(system, user, llm):
    prompt = ChatPromptTemplate.from_messages([
        ("system", system),
        ("user", user),
    ])

    return prompt | llm | StrOutputParser()


def chunks(chain, values):
    for chunk in chain.stream(values):
        if chunk:
            yield chunk


# =========================================
# PROMPTS
# =========================================

SCORER = """
You are an expert resume reviewer and technical recruiter.

Analyze the resume honestly. Include:
- Overall score out of 10 with explanation.
- Top 3 strengths.
- Top 3 weaknesses.
- Scores out of 10 for Skills, Projects and Internship/Experience,
  each with a one-line explanation.
- 3 specific Skills improvements.
- 3 specific Projects improvements.
- Suitable job roles.
- The single most important improvement.

Be objective and specific. Never invent skills, achievements or experience.
Keep the response under 400 words.
"""

ATS = """
You are an expert ATS evaluator and technical recruiter.

Evaluate this resume against the supplied job description. Include:
- Overall match score out of 100 with explanation.
- Skills match and missing skills.
- Experience match.
- Education match.
- Project relevance.
- JD keywords present and missing.
- Section scores out of 10 for Skills, Experience, Education and Projects.
- Five specific improvements.
- Recruiter verdict (Strong, Moderate or Weak) and whether to apply.

Prioritize mandatory requirements.
Never invent qualifications.
Distinguish skills not mentioned from skills the candidate lacks.
Do not inflate the score.
Keep the response under 500 words.
"""

COVER = """
You are an expert cover-letter writer.

Write a personalized 250-350 word cover letter using the supplied resume
and job description.

Mention the role, connect genuine skills/projects/experience to the
requirements, and use a professional natural tone.

Avoid clichés and generic flattery.
Never invent facts or company information.
Return only the cover letter.
"""

CAREER = """
You are an expert AI career advisor.

Give personalized guidance based on the supplied resume:
- Suitable roles.
- Skill gaps.
- Job-search strategy.
- Interview preparation.
- Practical learning and project roadmaps.

Never invent qualifications or experience.
Be honest and actionable.
Do not repeatedly summarize the resume.
Ask for clarification if needed.
Keep most answers short; expand only when useful.
Distinguish resume facts from recommendations.
"""


# =========================================
# HEALTH CHECK
# =========================================

@app.get("/")
def health():
    return {
        "status": "ok",
        "service": "Resume Genie API"
    }


# =========================================
# RESUME SCORER
# =========================================

@app.post("/api/resume-score")
async def resume_score(
    resume: UploadFile = File(...),
    provider: str = Form(...),
    api_key: str = Form(...),
):
    text = await get_resume(resume)
    llm = get_llm(provider, api_key, 0.2)

    chain = make_chain(
        SCORER,
        "Analyze this resume:\n\n{context}",
        llm
    )

    return StreamingResponse(
        chunks(chain, {"context": text}),
        media_type="text/plain; charset=utf-8"
    )


# =========================================
# ATS CHECKER
# =========================================

@app.post("/api/ats-check")
async def ats_check(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
    provider: str = Form(...),
    api_key: str = Form(...),
):
    if not job_description.strip():
        raise HTTPException(400, "Job description cannot be empty.")

    text = await get_resume(resume)
    llm = get_llm(provider, api_key, 0.2)

    chain = make_chain(
        ATS,
        "RESUME:\n{resume}\n\nJOB DESCRIPTION:\n{job_description}",
        llm
    )

    return StreamingResponse(
        chunks(
            chain,
            {
                "resume": text,
                "job_description": job_description
            }
        ),
        media_type="text/plain; charset=utf-8"
    )


# =========================================
# COVER LETTER
# =========================================

@app.post("/api/cover-letter")
async def cover_letter(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
    provider: str = Form(...),
    api_key: str = Form(...),
):
    if not job_description.strip():
        raise HTTPException(400, "Job description cannot be empty.")

    text = await get_resume(resume)
    llm = get_llm(provider, api_key, 0.4)

    chain = make_chain(
        COVER,
        "RESUME:\n{resume}\n\nJOB DESCRIPTION:\n{job_description}",
        llm
    )

    return StreamingResponse(
        chunks(
            chain,
            {
                "resume": text,
                "job_description": job_description
            }
        ),
        media_type="text/plain; charset=utf-8"
    )


# =========================================
# CAREER CHATBOT
# =========================================

@app.post("/api/career-chat")
async def career_chat(
    resume: UploadFile = File(...),
    question: str = Form(...),
    history: str = Form("[]"),
    provider: str = Form(...),
    api_key: str = Form(...),
):
    if not question.strip():
        raise HTTPException(400, "Question cannot be empty.")

    text = await get_resume(resume)

    try:
        raw = json.loads(history)

        if not isinstance(raw, list):
            raise ValueError()

        messages = []

        for item in raw[-40:]:
            if not isinstance(item, dict):
                continue

            content = str(item.get("content", ""))

            if item.get("role") == "user" and content:
                messages.append(HumanMessage(content=content))

            elif item.get("role") == "assistant" and content:
                messages.append(AIMessage(content=content))

    except Exception:
        raise HTTPException(400, "Invalid chat history.")

    llm = get_llm(provider, api_key, 0.5)

    prompt = ChatPromptTemplate.from_messages([
        ("system", CAREER + "\n\nCANDIDATE RESUME:\n{resume}"),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}"),
    ])

    chain = prompt | llm | StrOutputParser()

    return StreamingResponse(
        chunks(
            chain,
            {
                "resume": text,
                "chat_history": messages,
                "question": question
            }
        ),
        media_type="text/plain; charset=utf-8"
    )
