from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.3,
    api_key=os.getenv("GROQ_API_KEY")
)

prompt = PromptTemplate(
    input_variables=["analysis", "architecture"],
    template="""
You are a senior cloud architect.

PROJECT REQUIREMENTS ANALYSIS:
{analysis}

GENERATED ARCHITECTURE:
{architecture}

Explain clearly in simple language:
1. Overall system flow
2. Why each major component is used
3. Scalability approach
4. Security considerations
5. Trade-offs involved
"""
)

def explain_architecture(analysis: dict, architecture: dict) -> str:
    chain = prompt | llm

    response = chain.invoke({
        "analysis": analysis,
        "architecture": architecture
    })

    # ✅ RETURN RAW TEXT (NO JSON PARSING)
    return response.content.strip()
