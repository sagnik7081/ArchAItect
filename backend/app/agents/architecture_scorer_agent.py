# from langchain_groq import ChatGroq
# from langchain_core.prompts import PromptTemplate
# import os, json, re
# from dotenv import load_dotenv

# load_dotenv()

# # ---------------- LLM ----------------
# llm = ChatGroq(
#     model="openai/gpt-oss-20b",
#     temperature=0.2,
#     api_key=os.getenv("GROQ_API_KEY")
# )

# # ---------------- PROMPT (FIXED) ----------------
# prompt = PromptTemplate(
#     input_variables=["architecture"],
#     template="""
# You are a senior system architect.

# Evaluate the following system architecture.

# VERY IMPORTANT:
# Return ONLY valid JSON.
# No markdown.
# No explanation text.

# Required JSON format:
# {{
#   "scalability_score": number,
#   "security_score": number,
#   "cost_score": number,
#   "reliability_score": number,
#   "maintainability_score": number,
#   "risks": [string],
#   "improvement_suggestions": [string],
#   "final_verdict": string
# }}

# Architecture:
# {architecture}
# """
# )

# # ---------------- SAFE JSON PARSER ----------------
# def _safe_json_extract(text: str) -> dict:
#     try:
#         return json.loads(text)
#     except Exception:
#         pass

#     match = re.search(r"\{[\s\S]*\}", text)
#     if match:
#         try:
#             return json.loads(match.group())
#         except Exception:
#             pass

#     return {
#         "scalability_score": 5,
#         "security_score": 5,
#         "cost_score": 5,
#         "reliability_score": 5,
#         "maintainability_score": 5,
#         "risks": ["Invalid LLM response"],
#         "improvement_suggestions": ["Retry scoring"],
#         "final_verdict": "Scoring failed safely"
#     }

# # ---------------- MAIN FUNCTION ----------------
# def score_architecture(architecture: dict):
#     chain = prompt | llm

#     try:
#         response = chain.invoke({
#             "architecture": json.dumps(architecture)
#         })
#         return json.loads(response.content)

#     except RateLimitError:
#         time.sleep(6)  # wait for TPM reset
#         response = chain.invoke({
#             "architecture": json.dumps(architecture)
#         })
#         return json.loads(response.content)

#     except Exception as e:
#         return {
#             "scalability_score": 0,
#             "security_score": 0,
#             "cost_score": 0,
#             "reliability_score": 0,
#             "maintainability_score": 0,
#             "risks": ["LLM error"],
#             "improvement_suggestions": [],
#             "final_verdict": f"Scoring failed: {str(e)}"
#         }





from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
import os, json, re, time
from dotenv import load_dotenv

load_dotenv()

# ---------------- LLM ----------------
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_tokens=4096,
    reasoning_effort="low",
    api_key=os.getenv("GROQ_API_KEY")
)

# ---------------- PROMPT ----------------
prompt = PromptTemplate(
    input_variables=["architecture"],
    template="""
You are a senior system architect.

Evaluate the following system architecture.

VERY IMPORTANT:
Return ONLY valid JSON.
No markdown.
No explanation text.

Required JSON format (scores are numbers from 0 to 10):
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

REQUIRED_KEYS = [
    "scalability_score", "security_score", "cost_score",
    "reliability_score", "maintainability_score",
]


def _safe_json_extract(text: str):
    """Parse JSON even if the model wrapped it in code fences or extra text."""
    cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(cleaned)
    except Exception:
        match = re.search(r"\{[\s\S]*\}", cleaned)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass
    return None


def _is_rate_limit(exc: Exception) -> bool:
    text = f"{type(exc).__name__} {exc}".lower()
    return "429" in text or "rate limit" in text or "ratelimit" in text or "rate_limit" in text


def _failure(message: str) -> dict:
    return {
        "error": message,
        "scalability_score": 0,
        "security_score": 0,
        "cost_score": 0,
        "reliability_score": 0,
        "maintainability_score": 0,
        "risks": ["LLM error"],
        "improvement_suggestions": [],
        "final_verdict": f"Scoring failed: {message}"
    }


# ---------------- MAIN FUNCTION ----------------
def score_architecture(architecture: dict):
    chain = prompt | llm
    last_error = "unknown error"

    for attempt in range(1, 4):  # up to 3 attempts
        try:
            response = chain.invoke({"architecture": json.dumps(architecture)})
            parsed = _safe_json_extract(response.content or "")
            if isinstance(parsed, dict) and all(k in parsed for k in REQUIRED_KEYS):
                return parsed
            last_error = "invalid or incomplete JSON from LLM"
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if _is_rate_limit(exc):
                time.sleep(10 * attempt)  # back off, then retry
                continue
        # malformed JSON: short pause, then retry
        time.sleep(2)

    return _failure(last_error)