import html
import io
import logging
import re
import sys
from pathlib import Path
from typing import List

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader
from docx import Document

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.parsers.ParseResumeToJson import ParseResume
from scripts.parsers.ParseJobDescToJson import ParseJobDesc
from scripts.utils.tf_idf import calculate_tfidf_similarity, get_common_terms
from scripts.similarity.get_similarity_score import get_similarity_score
from .llm_explainer import explain_match

from ..schemas.resume_processor import (
    ResumeProcessorResponse, Job, Suggestion,
    VectorScore, CommonWord, Changes,
)


# Recognized technical skills and common variations.
SKILL_PATTERNS = {
    "Python": [r"python"],
    "C++": [r"c\+\+"],
    "SQL": [r"sql"],
    "Machine Learning": [r"machine learning"],
    "Deep Learning": [r"deep learning"],
    "NLP": [r"\bnlp\b", r"natural language processing"],
    "Scikit-learn": [r"scikit[\s-]?learn"],
    "PyTorch": [r"pytorch"],
    "TensorFlow": [r"tensorflow"],
    "Pandas": [r"pandas"],
    "NumPy": [r"numpy"],
    "Data Preprocessing": [r"data preprocessing", r"preprocessing"],
    "REST APIs": [r"rest apis?", r"restful apis?"],
    "FastAPI": [r"fastapi"],
    "Flask": [r"flask"],
    "Embeddings": [r"embeddings?"],
    "Vector Databases": [r"vector databases?"],
    "RAG": [r"\brag\b", r"retrieval augmented generation"],
    "Qdrant": [r"qdrant"],
    "Docker": [r"docker"],
    "PySpark": [r"pyspark"],
    "ETL/ELT": [r"etl", r"elt"],
    "Feature Engineering": [r"feature engineering"],
    "Data Pipelines": [r"data pipelines?"],
    "Azure": [r"azure"],
    "Git": [r"\bgit\b", r"github"],
    "Linux": [r"linux"],
    "Streamlit": [r"streamlit"],
    "FastAPI": [r"fastapi"],
    "Data Structures": [r"data structures"],
    "OOP": [r"object oriented programming", r"\boop\b"],
}


def extract_resume_text(file: UploadFile) -> str:
    filename = (file.filename or "").lower()
    file.file.seek(0)
    content = file.file.read()
    file.file.seek(0)

    if filename.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(content))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif filename.endswith(".docx"):
        doc = Document(io.BytesIO(content))
        text = "\n".join(p.text for p in doc.paragraphs)
        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " ".join(cell.text for cell in row.cells)
    else:
        raise HTTPException(400, "Only PDF and DOCX resumes are supported.")

    if not text.strip():
        raise HTTPException(400, "No readable text found in the resume.")

    return text


def detect_skills(text: str) -> set:
    found = set()
    for skill, patterns in SKILL_PATTERNS.items():
        for pattern in patterns:
            if re.search(r"(?<!\w)(?:" + pattern + r")(?!\w)", text, re.I):
                found.add(skill)
                break
    return found


def flatten_parser_terms(value) -> str:
    """Convert extracted parser keywords and keyterms into searchable text."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return " ".join(flatten_parser_terms(item) for item in value.values())
    if isinstance(value, (list, tuple, set)):
        return " ".join(flatten_parser_terms(item) for item in value)
    return ""


def get_skill_weights(job_text: str, job_skills: set) -> dict:
    """Give explicitly required skills more weight than preferred skills."""
    weights = {}

    required_pattern = re.compile(
        r"\b(required|mandatory|must have|essential|minimum qualification)\b",
        re.I,
    )
    preferred_pattern = re.compile(
        r"\b(preferred|nice to have|bonus|desirable|good to have)\b",
        re.I,
    )

    for skill in job_skills:
        weight = 1.0

        for pattern in SKILL_PATTERNS.get(skill, []):
            for match in re.finditer(pattern, job_text, re.I):
                start = max(
                    job_text.rfind(".", 0, match.start()),
                    job_text.rfind("\n", 0, match.start()),
                    job_text.rfind(";", 0, match.start()),
                ) + 1

                endings = [
                    position for position in (
                        job_text.find(".", match.end()),
                        job_text.find("\n", match.end()),
                        job_text.find(";", match.end()),
                    ) if position != -1
                ]
                end = min(endings) if endings else len(job_text)
                sentence = job_text[start:end]

                if required_pattern.search(sentence):
                    weight = 2.0
                    break
                if preferred_pattern.search(sentence):
                    weight = 0.75

            if weight == 2.0:
                break

        weights[skill] = weight

    return weights


def highlight_terms(job_text: str, terms: list) -> str:
    # One combined regex prevents nested/overlapping highlight tags.
    unique_terms = sorted(
        {term.strip() for term in terms if term and term.strip()},
        key=len,
        reverse=True,
    )

    safe_text = html.escape(job_text)

    if unique_terms:
        pattern = re.compile(
            r"(?<!\w)(?:" + "|".join(re.escape(t) for t in unique_terms) + r")(?!\w)",
            re.IGNORECASE,
        )
        safe_text = pattern.sub(
            lambda match: (
                '<span data-highlight="true">'
                + match.group(0)
                + "</span>"
            ),
            safe_text,
        )

    return "<p>" + safe_text.replace("\n", "<br/>") + "</p>"


def build_response(file: UploadFile, jobs: List[Job]) -> ResumeProcessorResponse:
    resume_text = extract_resume_text(file)

    # Reuse the existing project parsers.
    ParseResume(resume_text).get_JSON()
    resume_skills = detect_skills(resume_text)

    scores = []
    common_words = []
    suggestions = []
    explanations = []

    for job in jobs:
        job_text = (job.description or "").strip()
        if not job_text:
            job_text = "No job description provided."

        job_data = ParseJobDesc(job_text).get_JSON()

        # Combine lexical similarity, semantic similarity and skill coverage.
        tfidf_score = calculate_tfidf_similarity(resume_text, job_text)
        parser_terms = flatten_parser_terms(
            job_data.get("extracted_keywords", [])
        ) + " " + flatten_parser_terms(job_data.get("keyterms", []))
        job_skills = detect_skills(job_text + " " + parser_terms)

        semantic_score = None
        try:
            semantic_results = get_similarity_score(resume_text, job_text)
            if semantic_results:
                semantic_score = semantic_results[0]["score"]
        except Exception:
            logger.exception(
                "Qdrant semantic search failed for job %s; using local fallback",
                job.id,
            )

        if job_skills:
            matched_skills = job_skills.intersection(resume_skills)
            skill_weights = get_skill_weights(job_text, job_skills)
            total_weight = sum(skill_weights.values())
            matched_weight = sum(
                skill_weights[skill] for skill in matched_skills
            )
            skill_coverage = (
                matched_weight / total_weight * 100
                if total_weight else 0.0
            )

            if semantic_score is not None:
                final_score = (
                    0.25 * tfidf_score
                    + 0.35 * semantic_score
                    + 0.40 * skill_coverage
                )
            else:
                final_score = (0.4 * tfidf_score) + (0.6 * skill_coverage)

        elif semantic_score is not None:
            final_score = (0.5 * tfidf_score) + (0.5 * semantic_score)
        else:
            final_score = tfidf_score

        scores.append(VectorScore(
            jobId=job.id,
            score=max(0, min(100, round(final_score))),
        ))

        # Highlight common words and recognized skills.
        common_terms = get_common_terms(resume_text, job_text)
        common_terms.extend(job_skills.intersection(resume_skills))
        common_words.append(CommonWord(
            jobId=job.id,
            text=highlight_terms(job_text, common_terms),
        ))

        # Only suggest recognized technical skills missing from the resume.
        missing_skills = sorted(job_skills - resume_skills)

        changes = [
            Changes(
                changeFrom=f"Not detected: {skill}",
                changeTo=(
                    f"If you have hands-on experience with {skill}, "
                    "consider adding it to a relevant skills or project section."
                ),
            )
            for skill in missing_skills[:8]
        ]

        suggestions.append(Suggestion(jobId=job.id, changes=changes))

        explanations.append(
            explain_match(
                resume_text=resume_text,
                job_text=job_text,
                score=max(0, min(100, round(final_score))),
                matched_skills=sorted(job_skills.intersection(resume_skills)),
                missing_skills=missing_skills,
            )
            | {"jobId": job.id}
        )

    return ResumeProcessorResponse(
        vectorScoresSet=scores,
        commonWordsSet=common_words,
        suggestionsSet=suggestions,
        explanationsSet=explanations,
    )
