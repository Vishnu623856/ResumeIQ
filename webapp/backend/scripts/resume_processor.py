import html
import io
import re
import sys
from pathlib import Path
from typing import List

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader
from docx import Document

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.parsers.ParseResumeToJson import ParseResume
from scripts.parsers.ParseJobDescToJson import ParseJobDesc
from scripts.utils.tf_idf import calculate_tfidf_similarity, get_common_terms

from ..schemas.resume_processor import (
    ResumeProcessorResponse, Job, Suggestion,
    VectorScore, CommonWord, Changes,
)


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


def get_keywords(data: dict) -> list:
    keywords = (
        data.get("extracted_keywords")
        or data.get("keyterms")
        or data.get("key_words")
        or []
    )
    result = []
    for item in keywords:
        if isinstance(item, str):
            value = item
        elif isinstance(item, (list, tuple)) and item:
            value = str(item[0])
        else:
            continue
        value = value.strip().lower()
        if value and value not in result:
            result.append(value)
    return result


def build_response(file: UploadFile, jobs: List[Job]) -> ResumeProcessorResponse:
    resume_text = extract_resume_text(file)
    parsed_resume = ParseResume(resume_text).get_JSON()
    resume_keywords = get_keywords(parsed_resume)

    scores = []
    common_words = []
    suggestions = []

    for job in jobs:
        job_text = (job.description or "").strip()
        if not job_text:
            job_text = "No job description provided."

        parsed_job = ParseJobDesc(job_text).get_JSON()
        job_keywords = get_keywords(parsed_job)

        score = calculate_tfidf_similarity(resume_text, job_text)
        common_terms = get_common_terms(resume_text, job_text)

        scores.append(VectorScore(
            jobId=job.id,
            score=max(0, min(100, round(score))),
        ))

        highlighted = html.escape(job_text)
        for term in sorted(common_terms, key=len, reverse=True):
            if term.strip():
                highlighted = re.sub(
                    re.escape(term),
                    lambda m: '<span data-highlight="true">' + m.group(0) + '</span>',
                    highlighted,
                    flags=re.IGNORECASE,
                )

        common_words.append(CommonWord(
            jobId=job.id,
            text="<p>" + highlighted.replace("\n", "<br/>") + "</p>",
        ))

        missing = [
            word for word in job_keywords
            if word not in resume_keywords and word not in common_terms
        ]

        changes = [
            Changes(
                changeFrom=f"Not found: {word}",
                changeTo=(
                    f"Include '{word}' in a relevant skills or experience "
                    "section if it accurately reflects your experience."
                ),
            )
            for word in missing[:6]
        ]

        suggestions.append(Suggestion(jobId=job.id, changes=changes))

    return ResumeProcessorResponse(
        vectorScoresSet=scores,
        commonWordsSet=common_words,
        suggestionsSet=suggestions,
    )
