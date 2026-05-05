"""
RAG Core — retrieves relevant chunks from ChromaDB using langchain-chroma 1.x
"""
import logging
from typing import List, Tuple

from langchain_chroma import Chroma

from app.config import settings
from app.services.embedding_service import get_embeddings

logger = logging.getLogger(__name__)


def get_vector_store() -> Chroma:
    return Chroma(
        collection_name=settings.CHROMA_COLLECTION,
        embedding_function=get_embeddings(),
        persist_directory=settings.CHROMA_DB_PATH,
    )


def retrieve_relevant_chunks(
    query: str,
    k: int = 5,
    score_threshold: float = 0.0,   # 0.0 = return all results
) -> List[Tuple[str, str, float]]:
    """
    Returns list of (chunk_text, filename, similarity_score).
    """
    vs = get_vector_store()

    try:
        # First check if collection has any documents
        count = vs._collection.count()
        if count == 0:
            logger.info("ChromaDB collection is empty — no documents ingested yet")
            return []

        # Fetch min(k, count) to avoid errors when collection is small
        fetch_k = min(k, count)
        results = vs.similarity_search_with_relevance_scores(query, k=fetch_k)
    except Exception as e:
        logger.warning(f"RAG retrieval error: {e}")
        return []

    output = []
    for doc, score in results:
        if score >= score_threshold:
            output.append((
                doc.page_content,
                doc.metadata.get("filename", "Unknown"),
                round(score, 3),
            ))

    logger.info(f"Retrieved {len(output)}/{len(results)} chunks for: {query[:60]}...")
    return output


def build_rag_context(chunks: List[Tuple[str, str, float]]) -> str:
    """Format retrieved chunks as context string for the LLM prompt."""
    if not chunks:
        return "No relevant documents found in your knowledge base."

    parts = []
    for i, (text, filename, score) in enumerate(chunks, 1):
        parts.append(f"[Source {i}: {filename} | relevance: {score}]\n{text}")

    return "\n\n---\n\n".join(parts)
