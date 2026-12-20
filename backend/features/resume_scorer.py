from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from rich import print

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.2
)

resume_path = "data/Jayant_Jagtap_Data_Scientist.pdf"
loader = PyPDFLoader(resume_path)
document = loader.load()

context = "\n\n".join(doc.page_content for doc in document)


prompt = ChatPromptTemplate.from_messages([
    ("system", """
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
"""),
    ("user", "Analyze this resume:\n\n{context}")
])


chain = prompt | llm | StrOutputParser()

for chunk in chain.stream({"context": context}):
    print(chunk, end="", flush=True)

print("\n\n")
