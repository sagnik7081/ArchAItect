# from langchain_groq import ChatGroq
# from langchain_core.prompts import PromptTemplate
# import os, json
# from dotenv import load_dotenv

# load_dotenv()

# llm = ChatGroq(
#     model="openai/gpt-oss-20b",
#     temperature=0.2,
#     api_key=os.getenv("GROQ_API_KEY")
# )

# prompt = PromptTemplate(
#     input_variables=["architecture", "score"],
#     template="""
# You are a senior cloud architect.

# Given this architecture:
# {architecture}

# And this evaluation score:
# {score}

# Improve the architecture.

# Respond ONLY with valid JSON.
# Do NOT include markdown.
# Do NOT include explanations outside JSON.
# """
# )

# def improve_architecture(architecture: dict, score: dict):
#     chain = prompt | llm

#     response = chain.invoke({
#         "architecture": json.dumps(architecture),
#         "score": json.dumps(score)
#     })

#     # 🔥 HARD SAFETY
#     try:
#         return json.loads(response.content)
#     except Exception:
#         return {
#             "error": "LLM returned invalid JSON",
#             "raw_response": response.content
#         }



from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
import os, json, re
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_tokens=6000,
    reasoning_effort="low",
    api_key=os.getenv("GROQ_API_KEY")
)

# The improved architecture must keep the SAME shape the architecture agent
# produces, so the diagram, cost and scoring steps can all consume it.
prompt = PromptTemplate(
    input_variables=["architecture", "score"],
    template="""
You are a senior cloud architect.

Current architecture (JSON):
{architecture}

Its evaluation (scores, risks and suggestions):
{score}

Improve the architecture to fix the weakest scores and the listed risks.
Keep the answer CONCISE: each value is one short sentence or a short list.
Do not add implementation plans, timelines or extra top-level sections.

Return ONLY valid JSON with exactly these top-level keys:
- cloud_provider
- architecture_type
- components
- scalability
- security
- monitoring

No markdown and no text outside the JSON.
"""
)


def _parse_json(text: str):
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


def improve_architecture(architecture: dict, score: dict):
    chain = prompt | llm
    raw = ""

    # one retry: truncated or malformed replies are usually one-offs
    for _ in range(2):
        response = chain.invoke({
            "architecture": json.dumps(architecture),
            "score": json.dumps(score)
        })
        raw = response.content or ""
        parsed = _parse_json(raw)
        if parsed is not None:
            return parsed

    return {
        "error": "LLM returned invalid JSON",
        "raw_response": raw
    }