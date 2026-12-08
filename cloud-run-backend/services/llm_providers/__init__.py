"""
Multi-Provider LLM Abstraction Layer

Provides a unified interface for embeddings across multiple providers:
- OpenAI
- Voyage
- Vertex AI - fallback only

The factory function automatically selects the best available provider based on
environment variables and API key availability.

RAG generation is not here: it lives in services/rag_service.py
(get_rag_service), which uses OpenAI, or Vertex AI if enabled.
"""

from services.llm_providers.embedding_factory import get_embedding_service

__all__ = ['get_embedding_service']
