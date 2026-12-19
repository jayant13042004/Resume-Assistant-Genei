
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from rich import print
from rich.prompt import Prompt

load_dotenv()

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.2
)

# Load Resume
resume_path = "data/Jayant_Jagtap_Data_Scientist.pdf"

loader = PyPDFLoader(resume_path)
documents = loader.load()

resume_context = "\n\n".join(
    doc.page_content for doc in documents
)

# Get Job Description
print("\n[bold yellow]Paste the Job Description below.[/bold yellow]")
job_description = Prompt.ask("[bold cyan]Job Description[/bold cyan]")

# ATS Checker Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """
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
"""),

    ("user", """
CANDIDATE RESUME:

{resume}

JOB DESCRIPTION:

{job_description}

Evaluate the candidate's compatibility with this specific job.
""")
])

# Create Chain
chain = prompt | llm | StrOutputParser()

# Run ATS Analysis
print("\n[bold green]JD-Based ATS Analysis[/bold green]\n")

for chunk in chain.stream({
    "resume": resume_context,
    "job_description": job_description
}):
    print(chunk, end="", flush=True, highlight=False)

print()
