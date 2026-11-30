
import json
import logging
import os
from pathlib import Path
from uuid import uuid4

import cohere
import yaml
from qdrant_client import QdrantClient, models


# --------------------------------------------------
# Logging
# --------------------------------------------------

logging.basicConfig(
    filename="app_similarity_score.log",
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

READ_RESUME_FROM = PROJECT_ROOT / "Data" / "Processed" / "Resumes"
READ_JOB_DESCRIPTION_FROM = (
    PROJECT_ROOT / "Data" / "Processed" / "JobDescription"
)

CONFIG_PATH = PROJECT_ROOT / "scripts" / "similarity"


# --------------------------------------------------
# Configuration
# --------------------------------------------------

def read_config(filepath):
    """Read YAML configuration safely."""

    try:
        with open(filepath, "r") as file:
            return yaml.safe_load(file) or {}

    except FileNotFoundError:
        logger.error("Configuration file not found: %s", filepath)
        return {}

    except yaml.YAMLError:
        logger.exception("Invalid YAML configuration")
        return {}


def get_config():
    """Load default configuration and override it with local secrets."""

    config = read_config(CONFIG_PATH / "config.yml")
    local_config = read_config(CONFIG_PATH / "config.local.yml")

    for section, values in local_config.items():
        if isinstance(values, dict):
            config.setdefault(section, {})
            config[section].update(values)

    return config


def read_doc(path):
    """Read a processed JSON document."""

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# Cohere + Qdrant semantic search
# --------------------------------------------------

class QdrantSearch:

    def __init__(self, resumes, jd):

        self.resumes = resumes
        self.jd = jd

        config = get_config()

        self.cohere_key = config.get("cohere", {}).get("api_key")
        self.qdrant_key = config.get("qdrant", {}).get("api_key")
        self.qdrant_url = config.get("qdrant", {}).get("url")

        if not self.cohere_key:
            raise ValueError(
                "Cohere API key is missing. Configure it in config.local.yml."
            )

        if not self.qdrant_url or not self.qdrant_key:
            raise ValueError(
                "Qdrant URL or API key is missing. "
                "Configure them in config.local.yml."
            )

        self.cohere = cohere.Client(self.cohere_key)

        self.qdrant = QdrantClient(
            url=self.qdrant_url,
            api_key=self.qdrant_key,
        )

        self.collection_name = "resume_collection_name"

    # --------------------------------------------------
    # Generate embeddings
    # --------------------------------------------------

    def get_embedding(self, text):

        if not text or not text.strip():
            raise ValueError("Cannot generate an embedding for empty text.")

        try:
            response = self.cohere.embed([text], "large")

            embedding = list(map(float, response.embeddings[0]))

            return embedding, len(embedding)

        except Exception as error:
            logger.exception("Cohere embedding generation failed")
            raise RuntimeError(
                f"Could not generate Cohere embedding: {error}"
            ) from error

    # --------------------------------------------------
    # Create collection only when required
    # --------------------------------------------------

    def ensure_collection(self, vector_size):

        if not self.qdrant.collection_exists(self.collection_name):

            self.qdrant.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE,
                ),
            )

            logger.info("Created Qdrant collection")

        else:
            collection = self.qdrant.get_collection(
                self.collection_name
            )

            existing_size = collection.config.params.vectors.size

            if existing_size != vector_size:
                raise ValueError(
                    f"Qdrant collection dimension is {existing_size}, "
                    f"but Cohere returned {vector_size}. "
                    "Use a collection configured for the correct model."
                )

    # --------------------------------------------------
    # Store resume embeddings
    # --------------------------------------------------

    def update_qdrant(self):

        points = []

        for resume in self.resumes:

            vector, vector_size = self.get_embedding(resume)

            self.ensure_collection(vector_size)

            points.append(
                models.PointStruct(
                    id=str(uuid4()),
                    vector=vector,
                    payload={"text": resume},
                )
            )

        if points:
            self.qdrant.upsert(
                collection_name=self.collection_name,
                points=points,
            )

            logger.info("Resume embeddings stored in Qdrant")

    # --------------------------------------------------
    # Search using job description embedding
    # --------------------------------------------------

    def search(self):

        vector, _ = self.get_embedding(self.jd)

        if not self.qdrant.collection_exists(self.collection_name):
            raise ValueError(
                "Qdrant collection does not exist. "
                "Upload a resume before searching."
            )

        response = self.qdrant.query_points(
            collection_name=self.collection_name,
            query=vector,
            limit=30,
            with_payload=True,
        )

        results = []

        for hit in response.points:

            results.append(
                {
                    "text": (hit.payload or {}).get("text", ""),
                    "score": round(float(hit.score) * 100, 2),
                }
            )

        return results


# --------------------------------------------------
# Main similarity function
# --------------------------------------------------

def get_similarity_score(resume_string, job_description_string):

    logger.info("Started getting similarity score")

    qdrant_search = QdrantSearch(
        [resume_string],
        job_description_string,
    )

    qdrant_search.update_qdrant()

    search_result = qdrant_search.search()

    logger.info("Finished getting similarity score")

    return search_result


# --------------------------------------------------
# Standalone testing
# --------------------------------------------------

if __name__ == "__main__":

    resume_files = list(READ_RESUME_FROM.glob("*.json"))
    job_files = list(READ_JOB_DESCRIPTION_FROM.glob("*.json"))

    if not resume_files or not job_files:
        raise FileNotFoundError(
            "Processed resume or job description JSON files not found."
        )

    resume_dict = read_doc(resume_files[0])
    job_dict = read_doc(job_files[0])

    resume_string = " ".join(resume_dict["extracted_keywords"])
    jd_string = " ".join(job_dict["extracted_keywords"])

    final_result = get_similarity_score(
        resume_string,
        jd_string,
    )

    for result in final_result:
        print(result)
