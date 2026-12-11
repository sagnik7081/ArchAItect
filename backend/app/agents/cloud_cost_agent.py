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
#     input_variables=["architecture"],
#     template="""
# You are a cloud cost estimation expert.

# Given the following system architecture:
# {architecture}

# Estimate the approximate monthly cloud cost.

# Return ONLY valid JSON.
# Do not include markdown.
# Do not include explanations outside JSON.
# """
# )

# def estimate_cloud_cost(architecture: dict):
#     chain = prompt | llm

#     response = chain.invoke({
#         "architecture": json.dumps(architecture)
#     })

#     try:
#         return json.loads(response.content)
#     except Exception:
#         return {
#             "error": "Invalid JSON from LLM",
#             "raw_response": response.content
#         }


from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
import os, json, re
from dotenv import load_dotenv

load_dotenv()

# gpt-oss models "think" before answering. Without a token budget and a low
# reasoning effort, the thinking can use up the whole response and leave the
# answer empty, which is what produced {'error': 'Invalid JSON from LLM', 'raw_response': ''}.
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_tokens=4096,
    reasoning_effort="low",
    api_key=os.getenv("GROQ_API_KEY")
)

prompt = PromptTemplate(
    input_variables=["architecture"],
    template="""
You are a cloud cost estimation expert.

Given the following system architecture:
{architecture}

Estimate the approximate monthly cloud cost in USD.

Return ONLY valid JSON in exactly this shape (no markdown, no text outside JSON):
{{
  "estimated_monthly_cost_usd": number,
  "breakdown": {{ "<component name>": number }},
  "assumptions": [string],
  "cost_saving_tips": [string]
}}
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


def estimate_cloud_cost(architecture: dict):
    chain = prompt | llm
    raw = ""

    # one retry: an empty or unparsable reply is usually a one-off
    for _ in range(2):
        response = chain.invoke({"architecture": json.dumps(architecture)})
        raw = response.content or ""
        parsed = _parse_json(raw)
        if parsed is not None:
            return parsed

    return {
        "error": "Invalid JSON from LLM",
        "raw_response": raw
    }