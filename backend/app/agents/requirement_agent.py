import json
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
import re

load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.1-8b-instant",
    temperature=0.2
)

prompt = PromptTemplate(
    input_variables=["requirements"],
    template="""
You are a senior cloud and AI system architect.

Given the following project requirements:
{requirements}

Return:
1. Functional requirements
2. Non-functional requirements
3. Assumptions

Respond strictly in JSON.
"""
)

def analyze_requirements(requirements: str):
    chain = prompt | llm
    response = chain.invoke({"requirements": requirements})

    raw = response.content.strip()

    # Remove ```json fences if present
    cleaned = re.sub(r"^```json|```$", "", raw, flags=re.MULTILINE).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "error": "LLM returned invalid JSON",
            "raw_output": raw
        }

