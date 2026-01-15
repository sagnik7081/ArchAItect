from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
import os, json
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.2,
    api_key=os.getenv("GROQ_API_KEY")
)

prompt = PromptTemplate(
    input_variables=["from_arch", "to_arch", "diff"],
    template="""
You are a senior cloud architect.

Given:
OLD architecture:
{from_arch}

NEW architecture:
{to_arch}

Changes:
{diff}

Explain in simple professional language:
- Why the new version is better or worse
- Impact on scalability, cost, security, reliability
- Overall verdict

Return ONLY plain text (no markdown, no JSON).
"""
)

def explain_architecture_diff(from_arch, to_arch, diff):
    chain = prompt | llm
    response = chain.invoke({
        "from_arch": json.dumps(from_arch, indent=2),
        "to_arch": json.dumps(to_arch, indent=2),
        "diff": json.dumps(diff, indent=2)
    })
    return response.content.strip()
