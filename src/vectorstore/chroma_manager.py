"""ChromaDB persistence manager and embedding collection handler."""

import os
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions

from src.config import get_settings
from src.ingestion.models import VectorChunk
from src.utils.logger import logger


class ChromaManager:
    """Manages ChromaDB persistent vector storage, collection creation, and upserts."""

    _instance: Optional["ChromaManager"] = None

    def __init__(self, persist_directory: Optional[str] = None, collection_name: str = "airbnb_listings"):
        settings = get_settings()
        self.persist_directory = persist_directory or settings.CHROMA_PERSIST_DIRECTORY
        self.collection_name = collection_name
        os.makedirs(self.persist_directory, exist_ok=True)

        logger.info(f"Initializing ChromaDB client at: {self.persist_directory}")
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False)
        )

        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL_NAME}")
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=settings.EMBEDDING_MODEL_NAME
        )

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"}
        )

    @classmethod
    def get_instance(cls) -> "ChromaManager":
        """Singleton accessor for ChromaManager."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def upsert_chunks(self, chunks: List[VectorChunk]) -> int:
        """Idempotently upsert vector chunks into ChromaDB."""
        if not chunks:
            return 0

        ids = [chunk.chunk_id for chunk in chunks]
        documents = [chunk.text_content for chunk in chunks]
        metadatas = [chunk.to_metadata() for chunk in chunks]

        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
        logger.info(f"Upserted {len(chunks)} chunks into ChromaDB collection '{self.collection_name}'")
        return len(chunks)

    def get_collection_stats(self) -> Dict[str, Any]:
        """Return diagnostic metrics regarding collection count and breakdown."""
        total_count = self.collection.count()
        if total_count == 0:
            return {
                "total_chunks": 0,
                "chunks_by_property": {},
                "chunks_by_content_type": {}
            }

        data = self.collection.get(include=["metadatas"])
        metadatas = data.get("metadatas", []) or []

        chunks_by_property: Dict[str, int] = {}
        chunks_by_content_type: Dict[str, int] = {}

        for meta in metadatas:
            if not meta:
                continue
            prop = meta.get("property_id", "unknown")
            ctype = meta.get("content_type", "unknown")
            chunks_by_property[prop] = chunks_by_property.get(prop, 0) + 1
            chunks_by_content_type[ctype] = chunks_by_content_type.get(ctype, 0) + 1

        return {
            "total_chunks": total_count,
            "chunks_by_property": chunks_by_property,
            "chunks_by_content_type": chunks_by_content_type
        }

    def reset_collection(self) -> None:
        """Wipe collection for clean rebuilds."""
        logger.warning(f"Resetting ChromaDB collection '{self.collection_name}'")
        self.client.delete_collection(name=self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"}
        )
