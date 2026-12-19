from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv
from rich import print
from rich.prompt import Prompt

load_dotenv()

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.5
)

llm2 = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    temperature=0.5
)

llm3 = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.5
)

llm = llm.with_fallbacks([llm2, llm3])

# Load Resume
resume_path = "data/Jayant_Jagtap_Data_Scientist.pdf"

loader = PyPDFLoader(resume_path)
documents = loader.load()

resume_context = "\n\n".join(doc.page_content for doc in documents)

# Chatbot Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """
You are an expert AI career advisor and professional career coach.

Your task is to provide personalized career guidance based on the
candidate's resume.

CANDIDATE RESUME:
{resume}

Your responsibilities:

1. Career Guidance:
   - Suggest suitable career paths based on the candidate's profile.
   - Identify roles that align with their skills and experience.

2. Skill Gap Analysis:
   - Identify missing skills required for target roles.
   - Recommend what the candidate should learn next.
   - Prioritize skills based on industry relevance.

3. Job Search:
   - Suggest relevant job titles and industries.
   - Recommend strategies for improving employability.
   - Provide guidance on resume positioning and applications.

4. Interview Preparation:
   - Suggest technical and behavioral interview topics.
   - Generate relevant interview questions.
   - Help the candidate prepare answers based on their experience.

5. Career Development:
   - Suggest practical projects and certifications.
   - Create realistic learning roadmaps.
   - Recommend ways to improve their professional profile.

RULES:
- Personalize every response using the resume.
- Never invent qualifications, skills, or experience.
- Be honest about weaknesses and skill gaps.
- Give practical, actionable recommendations.
- Do not repeatedly summarize the resume.
- If information is missing, ask the candidate.
- Keep responses concise and easy to understand.
- Distinguish between facts from the resume and your recommendations.

For most of the questions answer in short, only give long answers where it feels important
"""),

    MessagesPlaceholder(variable_name="chat_history"),

    ("human", "{question}")
])

# Create Chain
chain = prompt | llm | StrOutputParser()

# Chat History
chat_history = []

print("\n[bold green]AI Career Guidance Chatbot[/bold green]")
print("[yellow]Ask anything about your career, skills, jobs or interviews.[/yellow]")
print("[dim]Type 'exit' to quit.[/dim]\n")

# Chat Loop
while True:

    question = Prompt.ask("\n[bold cyan]You[/bold cyan]")

    if question.lower() in ["exit", "quit"]:
        print("\n[bold green]Goodbye![/bold green]")
        break

    print("\n[bold green]Career Advisor:[/bold green]")

    response = ""

    for chunk in chain.stream({
        "resume": resume_context,
        "chat_history": chat_history,
        "question": question
    }):
        response += chunk
        print(chunk, end="", flush=True, highlight=False)

    print("\n")

    # Update Chat History
    chat_history.append(HumanMessage(content=question))
    chat_history.append(AIMessage(content=response))