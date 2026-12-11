# from langchain_core.prompts import PromptTemplate
# from langchain_groq import ChatGroq
# import os, json, re
# from dotenv import load_dotenv
# load_dotenv()


# llm = ChatGroq(
#     api_key=os.getenv("GROQ_API_KEY"),
#     model="openai/gpt-oss-20b",
#     temperature=0.3
# )

# prompt = PromptTemplate(
#     input_variables=["requirements_json"],
#     template="""
# You are a senior cloud solution architect.

# Given the following project requirements (JSON):
# {requirements_json}

# Design a scalable cloud architecture.

# Return STRICT JSON with:
# - cloud_provider
# - architecture_type
# - components
# - scalability
# - security
# - monitoring

# Do NOT add explanations. JSON only.
# """
# )

# def generate_architecture(requirements_json: dict):
#     chain = prompt | llm
#     response = chain.invoke(
#         {"requirements_json": json.dumps(requirements_json)}
#     )

#     raw = response.content.strip()
#     cleaned = re.sub(r"^```json|```$", "", raw, flags=re.MULTILINE).strip()

#     try:
#         return json.loads(cleaned)
#     except json.JSONDecodeError:
#         return {
#             "error": "Invalid JSON from LLM",
#             "raw_output": raw
#         }


from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
import os, json, re
from dotenv import load_dotenv
load_dotenv()


llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="openai/gpt-oss-20b",
    temperature=0.3,
    max_tokens=6000,
    reasoning_effort="low",
)

prompt = PromptTemplate(
    input_variables=["requirements_json"],
    template="""
You are a senior cloud solution architect.

Given the following project requirements (JSON):
{requirements_json}

Design a scalable cloud architecture. Keep every value concise (one short sentence
or a short list).

Return STRICT JSON with:
- cloud_provider
- architecture_type
- components
- scalability
- security
- monitoring

Do NOT add explanations. JSON only.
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


def generate_architecture(requirements_json: dict):
    chain = prompt | llm
    raw = ""

    # one retry: truncated or malformed replies are usually one-offs
    for _ in range(2):
        response = chain.invoke({"requirements_json": json.dumps(requirements_json)})
        raw = response.content or ""
        parsed = _parse_json(raw)
        if isinstance(parsed, dict):
            return parsed

    return {
        "error": "Invalid JSON from LLM",
        "raw_output": raw
    }