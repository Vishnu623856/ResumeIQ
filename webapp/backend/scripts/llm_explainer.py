import json
import logging
import os
from functools import lru_cache

from dotenv import load_dotenv
from groq import Groq

PROJECT_ROOT = __import__("pathlib").Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    return Groq(api_key=api_key)


def explain_match(resume_text, job_text, score, matched_skills, missing_skills):
    fallback = {
        "summary": (
            f"The resume has a calculated match score of {score}%. "
            "This score combines text similarity, semantic similarity "
            "and recognized skill coverage where available."
        ),
        "strengths": matched_skills[:6],
        "gaps": missing_skills[:6],
        "recommendations": [
            f"If you have practical experience with {skill}, add a relevant "
            "project or experience example to your resume."
            for skill in missing_skills[:3]
        ],
    }

    client = get_client()
    if client is None:
        return fallback

    prompt = f"""
You are an assistant explaining an AI resume-job match.
Use only facts supported by the supplied resume and job description.
Do not invent experience, skills, qualifications or achievements.
The match score has already been calculated; do not change it.

Calculated match score: {score}%
Detected matched skills: {matched_skills}
Detected missing skills: {missing_skills}

RESUME:
{resume_text[:9000]}

JOB DESCRIPTION:
{job_text[:6000]}

Return one JSON object with exactly these keys:
{{
  "summary": "A concise explanation of the match score.",
  "strengths": ["Relevant strengths supported by the resume."],
  "gaps": ["Relevant requirements not found in the resume."],
  "recommendations": ["Practical, honest improvements."]
}}
Keep each list to at most 4 short items. Do not suggest claiming skills
the candidate does not have. Return JSON only.
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            messages=[
                {"role": "system", "content": "You provide evidence-based resume matching explanations. Return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_completion_tokens=700,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or ""
        result = json.loads(content)

        return {
            "summary": str(result.get("summary") or fallback["summary"])[:1200],
            "strengths": [str(x)[:250] for x in result.get("strengths", [])[:4]],
            "gaps": [str(x)[:250] for x in result.get("gaps", [])[:4]],
            "recommendations": [
                str(x)[:400] for x in result.get("recommendations", [])[:4]
            ],
        }
    except Exception:
        logger.exception("Groq explanation failed; using rule-based explanation")
        return fallback
