import os
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

load_dotenv()

st.set_page_config(
    page_title="Resume Genie",
    page_icon="📄",
    layout="wide",
)

# ---------- Styling ----------
st.markdown(
    """
    <style>
        /* General text */
        html, body, [class*="st-"] {
            font-size: 16px;
        }

        /* Headings */
        h1 {
            font-size: 2.3rem !important;
        }

        h2 {
            font-size: 1.8rem !important;
        }

        h3 {
            font-size: 1.4rem !important;
        }

        /* Buttons */
        .stButton button {
            font-size: 16px !important;
            padding: 0.55rem 1.2rem !important;
        }

        /* Text inputs and text areas */
        .stTextInput input,
        .stTextArea textarea,
        .stSelectbox div {
            font-size: 16px !important;
        }

        /* Sidebar text */
        [data-testid="stSidebar"] {
            font-size: 16px;
        }

        /* Radio navigation */
        [data-testid="stSidebar"] .stRadio label {
            font-size: 16px !important;
        }

        /* File uploader */
        [data-testid="stFileUploader"] {
            font-size: 16px;
        }
    </style>
    <style>
        .block-container {padding-top: 2rem; padding-bottom: 3rem;}
        [data-testid="stSidebar"] {border-right: 1px solid rgba(128,128,128,.2);}
        .app-subtitle {color: #8b8b8b; margin-top: -0.7rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Header ----------
logo_path = Path("frontend/assets/Logo.png")
header_col1, header_col2 = st.columns([1, 8], vertical_alignment="center")
with header_col1:
    if logo_path.exists():
        st.image(str(logo_path), width=82)
    else:
        st.markdown("# 📄")
with header_col2:
    st.title("Resume Genie")
    st.markdown(
        '<p class="app-subtitle">Your AI-powered resume and career assistant.</p>',
        unsafe_allow_html=True,
    )

st.divider()


# ---------- Model and resume helpers ----------
@st.cache_resource
def get_gemini(model: str, temperature: float = 0.3):
    return ChatGoogleGenerativeAI(model=model, temperature=temperature)


@st.cache_resource
def get_groq(temperature: float = 0.2):
    return ChatGroq(model="openai/gpt-oss-120b", temperature=temperature)


def load_resume(uploaded_file) -> str:
    """Extract text from the uploaded PDF using PyPDFLoader."""
    if uploaded_file is None:
        raise ValueError("Please upload your resume PDF first.")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name

        pages = PyPDFLoader(temp_path).load()
        text = "\n\n".join(page.page_content for page in pages).strip()

        if not text:
            raise ValueError(
                "No selectable text was found in this PDF. It may be a scanned PDF."
            )
        return text
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def stream_chain(chain, inputs):
    """Stream LangChain output directly into the Streamlit page."""
    return st.write_stream(chain.stream(inputs))


def get_resume_text():
    """Use the uploaded resume and cache its extracted text in session state."""
    uploaded = st.session_state.get("resume_file")
    if uploaded is None:
        st.warning("Upload your resume PDF in the sidebar to use this feature.")
        return None

    # Re-extract only when the uploaded file changes.
    file_key = f"{uploaded.name}:{uploaded.size}"
    if st.session_state.get("resume_file_key") != file_key:
        try:
            st.session_state.resume_context = load_resume(uploaded)
            st.session_state.resume_file_key = file_key
        except Exception as exc:
            st.error(f"Could not read the resume: {exc}")
            return None

    return st.session_state.get("resume_context")


# ---------- Sidebar ----------
with st.sidebar:
    if logo_path.exists():
        st.image(str(logo_path), width=120)
    st.header("Workspace")
    st.file_uploader(
        "Upload your resume",
        type=["pdf"],
        key="resume_file",
        help="Upload a text-based PDF resume.",
    )
    st.caption("Your resume is used as context for the selected tool.")
    st.divider()
    page = st.radio(
        "Choose a feature",
        [
            "Resume Scorer",
            "ATS Checker",
            "Cover Letter Generator",
            "Career Guidance Chatbot",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Resume Assistant · AI-powered career tools")


# ---------- Resume Scorer ----------
if page == "Resume Scorer":
    st.header("Resume Scorer")
    st.write("Get an overall evaluation of your resume, including strengths and weaknesses.")

    if st.button("Score my resume", type="primary"):
        resume_context = get_resume_text()
        if resume_context:
            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        """
You are an expert resume reviewer and technical recruiter.

Analyze the candidate's resume and provide an honest, concise evaluation.

Include:
1. Overall Resume Score: Rate out of 10 with a brief explanation.
2. Top 3 Strengths: The strongest aspects of the resume.
3. Top 3 Weaknesses: The biggest areas needing improvement.
4. Section Scores: Rate Skills, Projects, and Internship/Experience separately out of 10, with a one-line explanation each.
5. Improvements:
   - 3 specific suggestions to improve the Skills section.
   - 3 specific suggestions to improve the Projects section.
6. Recruiter Verdict: Suitable job roles and one most important improvement.

Rules:
- Be honest, objective, and specific.
- Avoid generic advice and unnecessary explanations.
- Use bullet points and clear headings.
- Keep the entire response under 400 words.
- Never invent skills, achievements, or experience.
- Prioritize actionable feedback over lengthy explanations.
""",
                    ),
                    ("user", "Analyze this resume:\n\n{context}"),
                ]
            )
            chain = prompt | get_groq() | StrOutputParser()
            with st.spinner("Preparing your resume analysis..."):
                try:
                    st.subheader("Your resume analysis")
                    stream_chain(chain, {"context": resume_context})
                except Exception as exc:
                    st.error(f"Resume scoring failed: {exc}")


# ---------- ATS Checker ----------
elif page == "ATS Checker":
    st.header("JD-Based ATS Checker")
    st.write("Check how closely your resume matches a specific job description.")
    job_description = st.text_area(
        "Paste the job description",
        height=260,
        placeholder="Paste the complete job description here...",
    )

    if st.button("Analyze job match", type="primary"):
        resume_context = get_resume_text()
        if resume_context and job_description.strip():
            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        """
You are an expert ATS evaluator and technical recruiter.

Evaluate how well the candidate's resume matches the provided Job Description.

Include:
1. Overall Match Score: Rate out of 100 with a brief explanation.
2. Skills Match: Relevant skills found and important missing skills.
3. Experience Match: Relevance of internships and work experience.
4. Education Match: Compatibility with educational requirements.
5. Project Match: Relevance of projects to the job.
6. Keyword Analysis: Important JD keywords present and missing.
7. Section Scores: Skills, Experience, Education and Projects, each out of 10.
8. Improvements: Five specific suggestions to improve JD alignment.
9. Recruiter Verdict: Strong, Moderate or Weak Match, and whether the candidate should apply.

Rules:
- Evaluate against the specific JD, not general resume quality.
- Prioritize mandatory requirements.
- Never invent skills, experience or qualifications.
- Distinguish between missing skills and skills not mentioned.
- Do not inflate scores.
- Keep the response under 500 words.
- Use clear headings and concise bullet points.
""",
                    ),
                    (
                        "user",
                        """
CANDIDATE RESUME:

{resume}

JOB DESCRIPTION:

{job_description}

Evaluate the candidate's compatibility with this specific job.
""",
                    ),
                ]
            )
            chain = prompt | get_gemini("gemini-3.5-flash-lite", 0.2) | StrOutputParser()
            try:
                st.subheader("Job compatibility analysis")
                stream_chain(
                    chain,
                    {
                        "resume": resume_context,
                        "job_description": job_description,
                    },
                )
            except Exception as exc:
                st.error(f"ATS analysis failed: {exc}")
        elif not job_description.strip():
            st.warning("Please paste a job description.")


# ---------- Cover Letter Generator ----------
elif page == "Cover Letter Generator":
    st.header("Cover Letter Generator")
    st.write("Generate a personalized cover letter using your resume and a job description.")
    job_description = st.text_area(
        "Paste the job description",
        height=260,
        placeholder="Paste the job description here...",
    )

    if st.button("Generate cover letter", type="primary"):
        resume_context = get_resume_text()
        if resume_context and job_description.strip():
            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        """
You are an expert career consultant and professional cover letter writer.

Write a personalized, compelling cover letter based on the candidate's resume
and the provided job description.

Instructions:
1. Start with a professional greeting.
2. Clearly mention the position being applied for.
3. Highlight relevant skills, projects, internships, and achievements.
4. Connect the candidate's experience to the company's requirements.
5. Maintain a professional, confident, natural tone.
6. Avoid generic statements, clichés, and unnecessary flattery.
7. Never invent skills, achievements, experience, or qualifications.
8. Do not simply repeat the resume; explain why the candidate fits the role.
9. Keep the cover letter concise (250-350 words).
10. Do not invent company-specific information that isn't provided.

Return only the final cover letter.
""",
                    ),
                    (
                        "user",
                        """
Candidate Resume:

{resume}

Job Description:

{job_description}

Generate a personalized cover letter for this application.
""",
                    ),
                ]
            )
            chain = prompt | get_gemini("gemini-3.5-flash-lite", 0.4) | StrOutputParser()
            try:
                st.subheader("Generated cover letter")
                stream_chain(
                    chain,
                    {
                        "resume": resume_context,
                        "job_description": job_description,
                    },
                )
            except Exception as exc:
                st.error(f"Cover letter generation failed: {exc}")
        elif not job_description.strip():
            st.warning("Please paste a job description.")


# ---------- Career Guidance Chatbot ----------
elif page == "Career Guidance Chatbot":
    st.header("Career Guidance Chatbot")
    st.write("Ask questions about career paths, skills, job searches, and interviews.")

    resume_context = get_resume_text()
    if resume_context:
        if "career_chat_history" not in st.session_state:
            st.session_state.career_chat_history = []

        # Show previous messages.
        for message in st.session_state.career_chat_history:
            with st.chat_message("user" if isinstance(message, HumanMessage) else "assistant"):
                st.markdown(message.content)

        question = st.chat_input("Ask your career advisor a question...")
        if question:
            st.session_state.career_chat_history.append(HumanMessage(content=question))

            with st.chat_message("user"):
                st.markdown(question)

            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        """
You are an expert AI career advisor and professional career coach.

Provide personalized career guidance based on the candidate's resume.

Your responsibilities:
- Suggest suitable career paths and roles.
- Identify skill gaps and prioritize what to learn.
- Recommend job-search and resume-positioning strategies.
- Help with technical and behavioral interview preparation.
- Suggest practical projects and realistic learning roadmaps.

Rules:
- Personalize responses using the resume.
- Never invent qualifications, skills, or experience.
- Be honest about weaknesses and skill gaps.
- Give practical, actionable recommendations.
- Do not repeatedly summarize the resume.
- Ask for clarification when important information is missing.
- Keep most responses short; give longer answers only when useful.
- Distinguish resume facts from recommendations.

CANDIDATE RESUME:
{resume}
""",
                    ),
                    MessagesPlaceholder(variable_name="chat_history"),
                    ("human", "{question}"),
                ]
            )

            gemini = get_gemini("gemini-3.5-flash-lite", 0.5)
            gemini_fallback = get_gemini("gemini-3.1-flash-lite", 0.5)
            groq_fallback = get_groq(0.5)
            llm_with_fallbacks = gemini.with_fallbacks(
                [gemini_fallback, groq_fallback]
            )
            chain = prompt | llm_with_fallbacks | StrOutputParser()

            # The current question is passed separately, so only earlier turns
            # belong in chat_history.
            previous_history = st.session_state.career_chat_history[:-1]

            with st.chat_message("assistant"):
                try:
                    response = stream_chain(
                        chain,
                        {
                            "resume": resume_context,
                            "chat_history": previous_history,
                            "question": question,
                        },
                    )
                    st.session_state.career_chat_history.append(
                        AIMessage(content=response)
                    )
                except Exception as exc:
                    st.error(f"Career guidance failed: {exc}")

        if st.button("Clear conversation"):
            st.session_state.career_chat_history = []
            st.rerun()
