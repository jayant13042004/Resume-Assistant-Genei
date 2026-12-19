from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from rich import print

load_dotenv()

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.4
)

# Load Resume
resume_path = "data/Jayant_Jagtap_Data_Scientist.pdf"

loader = PyPDFLoader(resume_path)
documents = loader.load()

resume_context = "\n\n".join(doc.page_content for doc in documents)

# Get Job Description
job_description = input("Paste the Job Description: ")

# Cover Letter Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """
You are an expert career consultant and professional cover letter writer.

Your task is to generate a personalized, compelling cover letter
based on the candidate's resume and the provided job description.

Instructions:

1. Start with a professional greeting.
2. Clearly mention the position being applied for.
3. Highlight relevant skills, projects, internships, and achievements.
4. Connect the candidate's experience to the company's requirements.
5. Demonstrate genuine interest in the role and organization.
6. Maintain a professional, confident, and natural tone.
7. Avoid generic statements, clichés, and unnecessary flattery.
8. Never invent skills, achievements, experience, or qualifications.
9. Do not simply repeat the resume. Explain why the candidate is a
   good fit for the position.
10. Keep the cover letter concise (250-350 words).
11. Do not invent company-specific information that isn't provided.

Return only the final cover letter.
"""),

    ("user", """
Candidate Resume:

{resume}

Job Description:

{job_description}

Generate a personalized cover letter for this application.
""")
])

# Create Chain
chain = prompt | llm | StrOutputParser()

# Generate Cover Letter
print("\n[bold green]Generated Cover Letter:[/bold green]\n")

for chunk in chain.stream({
    "resume": resume_context,
    "job_description": job_description
}):
    print(chunk, end="", flush=True, highlight=False)

print()