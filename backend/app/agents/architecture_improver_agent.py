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
    input_variables=["architecture", "score"],
    template="""
You are a senior cloud architect.

Given this architecture:
{architecture}

And this evaluation score:
{score}

Improve the architecture.

Respond ONLY with valid JSON.
Do NOT include markdown.
Do NOT include explanations outside JSON.
"""
)

def improve_architecture(architecture: dict, score: dict):
    chain = prompt | llm

    response = chain.invoke({
        "architecture": json.dumps(architecture),
        "score": json.dumps(score)
    })

    # 🔥 HARD SAFETY
    try:
        return json.loads(response.content)
    except Exception:
        return {
            "error": "LLM returned invalid JSON",
            "raw_response": response.content
        }
