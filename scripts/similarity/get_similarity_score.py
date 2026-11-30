import json
import logging
import os
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

import yaml
from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models

logging.basicConfig(
    filename="app_similarity_score.log",
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
READ_RESUME_FROM = PROJECT_ROOT / "Data" / "Processed" / "Resumes"
READ_JOB_DESCRIPTION_FROM = PROJECT_ROOT / "Data" / "Processed" / "JobDescription"
CONFIG_PATH = PROJECT_ROOT / "scripts" / "similarity"

MODEL_NAME = "BAAI/bge-small-en-v1.5"
COLLECTION_NAME = "resumeiq_resumes_bge_small"

_embedding_model = None


def read_config(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            return yaml.safe_load(file) or {}
    except FileNotFoundError:
        return {}
    except yaml.YAMLError:
        logger.exception("Invalid YAML configuration")
        return {}


def get_config():
    config = read_config(CONFIG_PATH / "config.yml")
    local_config = read_config(CONFIG_PATH / "config.local.yml")

    for section, values in local_config.items():
        if isinstance(values, dict):
            config.setdefault(section, {})
            config[section].update(values)

    return config


def read_doc(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        logger.info("Loading local embedding model: %s", MODEL_NAME)
        _embedding_model = TextEmbedding(model_name=MODEL_NAME)

    return _embedding_model


class QdrantSearch:
    def __init__(self, resumes, jd):
        self.resumes = resumes
        self.jd = jd

        config = get_config()
        qdrant_config = config.get("qdrant", {})

        url = os.getenv("QDRANT_URL") or qdrant_config.get("url") or "http://localhost:6333"
        api_key = os.getenv("QDRANT_API_KEY") or qdrant_config.get("api_key") or None

        self.qdrant = QdrantClient(url=url, api_key=api_key)
        self.collection_name = COLLECTION_NAME
        self.embedding_model = get_embedding_model()
        self.resume_point_ids = []

    def get_embedding(self, text):
        if not text or not text.strip():
            raise ValueError("Cannot generate an embedding for empty text.")

        vector = next(self.embedding_model.embed([text]))
        return [float(value) for value in vector]

    def ensure_collection(self, vector_size):
        if not self.qdrant.collection_exists(self.collection_name):
            self.qdrant.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE,
                ),
            )
            logger.info("Created Qdrant collection: %s", self.collection_name)
            return

        collection = self.qdrant.get_collection(self.collection_name)
        existing_size = collection.config.params.vectors.size

        if existing_size != vector_size:
            raise ValueError(
                f"Collection dimension is {existing_size}, "
                f"but the embedding model produces {vector_size}. "
                "Use a separate collection for this embedding model."
            )

    def update_qdrant(self):
        points = []

        for resume in self.resumes:
            vector = self.get_embedding(resume)
            self.ensure_collection(len(vector))

            # Reuse the same point ID when the same resume is submitted again.
            point_id = str(uuid5(NAMESPACE_URL, resume))
            self.resume_point_ids.append(point_id)

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={"text": resume},
                )
            )

        if points:
            self.qdrant.upsert(
                collection_name=self.collection_name,
                points=points,
            )
            logger.info("Stored resume embeddings in Qdrant")

    def search(self):
        vector = self.get_embedding(self.jd)

        if not self.qdrant.collection_exists(self.collection_name):
            raise ValueError("Qdrant collection does not exist. Upload a resume first.")

        response = self.qdrant.query_points(
            collection_name=self.collection_name,
            query=vector,
            limit=len(self.resume_point_ids),
            with_payload=True,
            query_filter=models.Filter(
                must=[
                    models.HasIdCondition(has_id=self.resume_point_ids)
                ]
            ),
        )

        return [
            {
                "text": (hit.payload or {}).get("text", ""),
                "score": round(max(0.0, min(1.0, float(hit.score))) * 100, 2),
            }
            for hit in response.points
        ]


def get_similarity_score(resume_string, job_description_string):
    logger.info("Started local Qdrant similarity search")

    search = QdrantSearch([resume_string], job_description_string)
    search.update_qdrant()
    results = search.search()

    logger.info("Finished local Qdrant similarity search")
    return results


if __name__ == "__main__":
    resume_files = list(READ_RESUME_FROM.glob("*.json"))
    job_files = list(READ_JOB_DESCRIPTION_FROM.glob("*.json"))

    if not resume_files or not job_files:
        raise FileNotFoundError(
            "Processed resume or job description JSON files not found."
        )

    resume_dict = read_doc(resume_files[0])
    job_dict = read_doc(job_files[0])

    result = get_similarity_score(
        " ".join(resume_dict["extracted_keywords"]),
        " ".join(job_dict["extracted_keywords"]),
    )

    for item in result:
        print(item)
