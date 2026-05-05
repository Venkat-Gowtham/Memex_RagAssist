"""
Embedding Service — wraps local (sentence-transformers) or OpenAI embeddings.
Uses langchain-huggingface (modern, non-deprecated) for local embeddings.
"""
import logging
from app.config import settings

logger = logging.getLogger(__name__)

_embedding_model = None


def get_embeddings():
    global _embedding_model
    if _embedding_model is not None:
        return _embedding_model

    if settings.EMBEDDING_PROVIDER == "openai":
        from langchain_openai import OpenAIEmbeddings
        logger.info("Using OpenAI embeddings (text-embedding-3-small)")
        _embedding_model = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=settings.OPENAI_API_KEY,
        )
    else:
        # Try the modern langchain-huggingface first, fall back to community
        try:
            from langchain_huggingface import HuggingFaceEmbeddings
        except ImportError:
            from langchain_community.embeddings import HuggingFaceEmbeddings  # type: ignore

        logger.info("Using local HuggingFace embeddings (all-MiniLM-L6-v2)")
        _embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

    return _embedding_model
