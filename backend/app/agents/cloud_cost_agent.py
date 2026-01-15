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
    input_variables=["architecture"],
    template="""
You are a cloud cost estimation expert.

Given the following system architecture:
{architecture}

Estimate the approximate monthly cloud cost.

Return ONLY valid JSON.
Do not include markdown.
Do not include explanations outside JSON.
"""
)

def estimate_cloud_cost(architecture: dict):
    chain = prompt | llm

    response = chain.invoke({
        "architecture": json.dumps(architecture)
    })

    try:
        return json.loads(response.content)
    except Exception:
        return {
            "error": "Invalid JSON from LLM",
            "raw_response": response.content
        }
