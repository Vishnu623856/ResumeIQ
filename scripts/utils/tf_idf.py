from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def calculate_tfidf_similarity(resume_text: str, job_text: str) -> float:
    """Calculate lexical similarity between a resume and job description."""

    if not resume_text.strip() or not job_text.strip():
        return 0.0

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:
        vectors = vectorizer.fit_transform([resume_text, job_text])
        score = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        return round(float(score) * 100, 2)
    except ValueError:
        return 0.0


def get_common_terms(resume_text: str, job_text: str) -> list:
    """Return meaningful terms appearing in both documents."""

    if not resume_text.strip() or not job_text.strip():
        return []

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:
        vectors = vectorizer.fit_transform([resume_text, job_text])
        features = vectorizer.get_feature_names_out()

        resume_terms = set(vectors[0].nonzero()[1])
        job_terms = set(vectors[1].nonzero()[1])

        common_indices = resume_terms.intersection(job_terms)

        return sorted(
            [features[index] for index in common_indices]
        )
    except ValueError:
        return []


def do_tfidf(token):
    """Keep the original function available for existing code."""

    tfidf = TfidfVectorizer()
    words = tfidf.fit_transform(token)
    return " ".join(tfidf.get_feature_names_out())
