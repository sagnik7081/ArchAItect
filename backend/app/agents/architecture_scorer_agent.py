from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
import os, json, re
from dotenv import load_dotenv

load_dotenv()

# ---------------- LLM ----------------
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.2,
    api_key=os.getenv("GROQ_API_KEY")
)

# ---------------- PROMPT (FIXED) ----------------
prompt = PromptTemplate(
    input_variables=["architecture"],
    template="""
You are a senior system architect.

Evaluate the following system architecture.

VERY IMPORTANT:
Return ONLY valid JSON.
No markdown.
No explanation text.

Required JSON format:
{{
  "scalability_score": number,
  "security_score": number,
  "cost_score": number,
  "reliability_score": number,
  "maintainability_score": number,
  "risks": [string],
  "improvement_suggestions": [string],
  "final_verdict": string
}}

Architecture:
{architecture}
"""
)

# ---------------- SAFE JSON PARSER ----------------
def _safe_json_extract(text: str) -> dict:
    try:
        return json.loads(text)
    except Exception:
        pass

    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass

    return {
        "scalability_score": 5,
        "security_score": 5,
        "cost_score": 5,
        "reliability_score": 5,
        "maintainability_score": 5,
        "risks": ["Invalid LLM response"],
        "improvement_suggestions": ["Retry scoring"],
        "final_verdict": "Scoring failed safely"
    }

# ---------------- MAIN FUNCTION ----------------
def score_architecture(architecture: dict):
    chain = prompt | llm

    try:
        response = chain.invoke({
            "architecture": json.dumps(architecture)
        })
        return json.loads(response.content)

    except RateLimitError:
        time.sleep(6)  # wait for TPM reset
        response = chain.invoke({
            "architecture": json.dumps(architecture)
        })
        return json.loads(response.content)

    except Exception as e:
        return {
            "scalability_score": 0,
            "security_score": 0,
            "cost_score": 0,
            "reliability_score": 0,
            "maintainability_score": 0,
            "risks": ["LLM error"],
            "improvement_suggestions": [],
            "final_verdict": f"Scoring failed: {str(e)}"
        }