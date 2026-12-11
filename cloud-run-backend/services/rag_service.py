"""
RAG (Retrieval-Augmented Generation) Service

Provides question-answering capabilities by combining vector search retrieval
with LLM generation, grounding answers in the knowledge base.
"""

import logging
from typing import Dict, List, Any, Optional
import json
from datetime import datetime
import os
import re

from google.cloud import firestore

from services.embedding_service import get_embedding_service
from mcp_server.tools.vector_search import search_semantic
from utils.logging import structured_logger
from gemini_model import log_model_version, output_limit
from config.database import db as firestore_db

logger = logging.getLogger(__name__)

# Collection to check, in order, for a direct focus_id lookup, and the
# search_data key each one's hit should be filed under (matches the keys
# search_semantic() already returns, so the existing per-type formatting
# loops in answer_question() pick it up with no further change).
_FOCUS_ID_COLLECTIONS = [
    ("research_papers", "papers"),
    ("glmp_processes", "glmp_processes"),
    ("atap_graphs", "math_processes"),
    ("chemistry_processes", "chemistry_processes"),
    ("physics_processes", "physics_processes"),
    ("computer_science_processes", "computer_science_processes"),
    ("biology_processes", "biology_processes"),
    ("science_videos", "videos"),
]


def _fetch_focus_document(focus_id: str) -> "tuple[Optional[str], Optional[dict]]":
    """Direct point lookup by document ID, tried across every content collection.

    Semantic search on a query string with the focus_id appended (the prior
    behavior) does not reliably surface the specific document being asked
    about -- an opaque ID like `biorxiv_10.64898_2026.07.02.736007` carries
    almost no signal to an embedding model next to natural-language question
    text, so retrieval was effectively still just matching the question alone
    (found 2026-08-04: a "explain this paper" query surfaced an unrelated
    paper about what a preprint server is, never the clicked document).
    A focus_id names one exact document; fetch it directly rather than hope
    it wins a top-K semantic ranking against its own question text.

    Returns (search_data_key, minimal_field_dict) on the first collection
    that has the document, or (None, None) if it isn't found anywhere. Only
    the fields the existing formatting loops in answer_question() actually
    read are copied out -- not the raw Firestore doc -- so this never has to
    handle embedding vectors or Firestore-specific types (timestamps, etc.).
    """
    for collection_name, search_data_key in _FOCUS_ID_COLLECTIONS:
        try:
            snap = firestore_db.collection(collection_name).document(focus_id).get()
        except Exception as e:
            structured_logger.warning(
                f"focus_id lookup failed for collection {collection_name}: {e}"
            )
            continue
        if not snap.exists:
            continue
        raw = snap.to_dict() or {}
        if search_data_key == "papers":
            doc = {
                "title": raw.get("title", ""),
                "abstract": raw.get("abstract", ""),
                "doi": raw.get("doi", ""),
                "paper_id": focus_id,
                "id": focus_id,
                "similarity_score": 1.0,
            }
        elif search_data_key == "videos":
            doc = {
                "title": raw.get("title", ""),
                "description": raw.get("description", ""),
                "video_id": raw.get("video_id") or focus_id,
                "url": raw.get("video_url") or raw.get("url"),
                "source_id": raw.get("source_id"),
                "id": focus_id,
                "similarity_score": 1.0,
            }
        else:
            doc = {
                "title": raw.get("title") or raw.get("name", ""),
                "description": raw.get("description", ""),
                "process_id": focus_id,
                "id": focus_id,
                "similarity_score": 1.0,
            }
        return search_data_key, doc
    return None, None


def _record_focus_fallback(focus_id: str) -> None:
    """Persist a counter every time a focus_id fails to resolve (item 42,
    GLMP_MASTER_TODO.md). Item 34's fix logged this case with a
    structured_logger.warning and nothing else -- fine for a one-off, but if
    a frontend bug, a renamed ID, or a new content collection not yet in
    _FOCUS_ID_COLLECTIONS starts causing this regularly, that log line is
    invisible to anyone not actively reading Cloud Run logs. This makes the
    rate visible instead: a single counter doc, read into
    knowledge-engine-status.json by generate_status_page.py, surfaced in
    glmp's AUTO-STATUS by build_master_todo.py -- same shape as the
    findability probe (item 21).

    Fail-soft by design: a metrics-write failure must never break the
    actual RAG response, so this only ever logs on error, never raises.
    """
    try:
        firestore_db.collection("system_metrics").document("rag_focus_fallback").set(
            {
                "count": firestore.Increment(1),
                "last_fired_at": firestore.SERVER_TIMESTAMP,
                "last_focus_id": focus_id,
            },
            merge=True,
        )
    except Exception as e:
        structured_logger.warning(f"Failed to record focus_fallback metric: {e}")


def _env_flag(name: str, default: str = "0") -> bool:
    return (os.getenv(name, default) or "").strip().lower() in {"1", "true", "yes", "y", "on"}

VERTEX_AI_DISABLED = _env_flag("DISABLE_VERTEX_AI") or _env_flag("COPERNICUS_DISABLE_VERTEX_AI")

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "i",
    "in", "is", "it", "of", "on", "or", "that", "the", "this", "to", "was", "were",
    "what", "when", "where", "which", "who", "why", "with", "you", "your"
}

def _tokenize(text: str) -> List[str]:
    tokens = [t for t in re.split(r"[^a-zA-Z0-9]+", (text or "").lower()) if t]
    filtered = [t for t in tokens if (t not in _STOPWORDS) and (len(t) >= 3)]
    return filtered or tokens

def _extract_snippet(text: str, tokens: List[str], max_len: int = 320) -> str:
    if not text:
        return ""
    t = " ".join(str(text).split())
    lower = t.lower()
    if not tokens:
        return t[:max_len]
    sentences = re.split(r"(?<=[.!?])\s+", t)
    for s in sentences:
        ls = s.lower()
        if any(tok in ls for tok in tokens):
            return s.strip()[:max_len]
    for tok in tokens:
        idx = lower.find(tok)
        if idx >= 0:
            start = max(0, idx - 120)
            end = min(len(t), idx + max_len)
            return t[start:end].strip()
    return t[:max_len]

# Vertex AI imports
try:
    import google.generativeai as genai
    import vertexai
    VERTEX_AI_AVAILABLE = True
except ImportError:
    genai = None
    vertexai = None
    VERTEX_AI_AVAILABLE = False

# OpenAI chat imports
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OpenAI = None
    OPENAI_AVAILABLE = False


class RAGService:
    """
    RAG service for question-answering using knowledge base retrieval.
    
    Combines:
    1. Vector search to retrieve relevant content
    2. Context formatting with citations
    3. LLM generation with grounded context
    """
    
    def __init__(self):
        """Initialize RAG service with embedding and LLM clients."""
        self.embedding_service = None
        try:
            self.embedding_service = get_embedding_service()
        except Exception as e:
            structured_logger.warning(f"Embedding service unavailable for RAG: {e}")

        self.openai_client = None
        self.model = None  # Vertex GenerativeModel when used
        self.model_name = "none"
        self.llm_provider: Optional[str] = None

        rag_provider = os.getenv("RAG_PROVIDER", "").strip().lower()

        # OpenAI chat (preferred when key is available — same provider as embeddings)
        if rag_provider in ("", "openai", "auto") and OPENAI_AVAILABLE:
            from services.llm_providers.secret_manager_helpers import get_openai_api_key
            api_key = get_openai_api_key()
            if api_key:
                try:
                    self.openai_client = OpenAI(api_key=api_key)
                    self.model_name = os.getenv("OPENAI_RAG_MODEL", "gpt-4o-mini")
                    self.llm_provider = "openai"
                    structured_logger.info(
                        "RAG LLM initialized with OpenAI",
                        model=self.model_name,
                    )
                except Exception as e:
                    structured_logger.warning(f"Failed to initialize OpenAI for RAG: {e}")

        # Vertex AI fallback when OpenAI is unavailable
        if (
            self.llm_provider is None
            and rag_provider in ("", "vertex_ai", "vertex", "auto")
            and VERTEX_AI_AVAILABLE
            and not VERTEX_AI_DISABLED
        ):
            try:
                GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "regal-scholar-453620-r7")
                VERTEX_AI_REGION = os.getenv("GCP_REGION", "us-central1")
                vertexai.init(project=GCP_PROJECT_ID, location=VERTEX_AI_REGION)
                from vertexai.generative_models import GenerativeModel
                from gemini_model import GEMINI_MODEL   # one model for every Gemini call (#274)
                self.model = GenerativeModel(GEMINI_MODEL)
                self.model_name = GEMINI_MODEL
                self.llm_provider = "vertex"
                structured_logger.info("RAG LLM initialized with Vertex AI (fallback)")
            except Exception as e:
                structured_logger.warning(f"Failed to initialize Vertex AI for RAG: {e}")
                self.model = None

        if self.llm_provider is None:
            structured_logger.warning(
                "No LLM available for RAG generation (retrieval-only mode)"
            )

    @property
    def llm_available(self) -> bool:
        return self.openai_client is not None or self.model is not None

    def _generate_answer(self, prompt: str) -> str:
        """Generate an answer using OpenAI chat or Vertex Gemini."""
        if self.openai_client:
            response = self.openai_client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful scientific research assistant.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=1024,
            )
            return (response.choices[0].message.content or "").strip()

        if self.model:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.2,
                    # 1024 before #274; a 3.x model's thinking counts against the limit, so it gets THINKING_HEADROOM more
                    "max_output_tokens": output_limit(self.model_name, 1024),
                },
            )
            log_model_version(self.model_name, response, "rag")
            return response.text

        raise RuntimeError("No LLM configured for RAG generation")
    
    async def answer_question(
        self,
        question: str,
        max_context_items: int = 5,
        content_types: Optional[List[str]] = None,
        include_sources: bool = True,
        mode: str = "general",
        focus_id: Optional[str] = None,
        question_scope: Optional[str] = None,
        engine_tags: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Answer a question using RAG (Retrieval-Augmented Generation).

        Args:
            question: User's question
            max_context_items: Maximum number of retrieved items to use as context
            content_types: Types of content to search (default: all)
            include_sources: Whether to include source citations
            question_scope: Scope paper retrieval to a declared question/frontier
                id (e.g. 'glmp-q1') -- matches acquisition_matches[].question or
                cited_for_question (GLMP_MASTER_TODO.md item 53). Named
                `question_scope` rather than reusing `question` to avoid
                colliding with the user's actual question text, this
                parameter's neighbor.
            engine_tags: Scope paper retrieval to one engine's full tag list
                (architecture review Phase 2, gap 1, 2026-10-04) -- already
                resolved and validated by the route via
                config.engine_registry.resolve_engine_tags_or_400(). Mutually
                exclusive with question_scope by the route's own validation.

        Returns:
            Dictionary with answer, citations, sources, and metadata
        """
        try:
            # Step 1: Retrieve relevant content using vector search
            structured_logger.info(
                "Retrieving relevant content for RAG",
                question=question[:100],
                max_context=max_context_items,
                mode=mode,
                focus_id=focus_id,
            )
            
            # A focus_id names one exact document to explain -- semantic search
            # still runs on the plain question (to find neighbors/context), but
            # the focus document itself is fetched directly, not hoped into the
            # top-K semantic result. See _fetch_focus_document() for why.
            search_query = question

            if content_types is None:
                content_types = [
                    "papers", "podcasts", "videos", "glmp", "math", "chemistry",
                    "physics", "computer_science", "biology",
                ]

            search_result = await search_semantic(
                query=search_query,
                content_types=content_types,
                limit=max_context_items,
                distance_threshold=0.8,  # Slightly more lenient for RAG
                question=question_scope,
                engine_tags=engine_tags,
            )

            search_data = json.loads(search_result)
            retrieval_method = search_data.get("search_method", "vector_semantic")

            if focus_id and mode in ("paper_explanation", "concept_explanation"):
                focus_key, focus_doc = _fetch_focus_document(focus_id)
                if focus_doc:
                    id_field = "paper_id" if focus_key == "papers" else "process_id"
                    already_present = any(
                        item.get(id_field) == focus_id or item.get("id") == focus_id
                        for item in search_data.get(focus_key, [])
                    )
                    if not already_present:
                        search_data.setdefault(focus_key, []).insert(0, focus_doc)
                    structured_logger.info(
                        "Focus document resolved via direct lookup",
                        focus_id=focus_id,
                        collection_key=focus_key,
                        already_in_semantic_results=already_present,
                    )
                else:
                    structured_logger.warning(
                        "focus_id provided but not found in any known collection; "
                        "falling back to semantic-only retrieval",
                        focus_id=focus_id,
                    )
                    _record_focus_fallback(focus_id)
            
            # Step 2: Format context with citations
            context_parts = []
            citations = []
            citation_number = 1
            
            # Process papers
            for paper in search_data.get("papers", [])[:max_context_items]:
                title = paper.get("title", "Untitled Paper")
                abstract = paper.get("abstract", "")
                paper_id = paper.get("paper_id") or paper.get("id", "")
                doi = paper.get("doi", "")
                similarity = paper.get("similarity_score", 0)
                
                context_parts.append(
                    f"[{citation_number}] {title}\n"
                    f"Abstract: {abstract[:500] if abstract else 'No abstract available'}\n"
                    f"DOI: {doi if doi else 'N/A'}"
                )
                
                citations.append({
                    "number": citation_number,
                    "type": "paper",
                    "title": title,
                    "paper_id": paper_id,
                    "doi": doi,
                    "pmid": paper.get("pmid"),
                    "arxiv_id": paper.get("arxiv_id"),
                    "url": paper.get("url"),
                    "similarity_score": round(similarity, 3)
                })
                citation_number += 1
            
            # Process podcasts
            for podcast in search_data.get("podcasts", [])[:max_context_items]:
                result = podcast.get("result", {})
                title = result.get("title") or podcast.get("title", "Untitled Podcast")
                description = result.get("description") or podcast.get("description", "")
                job_id = podcast.get("job_id") or podcast.get("id", "")
                similarity = podcast.get("similarity_score", 0)
                
                # Get transcript snippet if available
                script = result.get("script", "")[:300] if result.get("script") else ""
                transcript_text = f"\nTranscript excerpt: {script}" if script else ""
                
                context_parts.append(
                    f"[{citation_number}] {title}\n"
                    f"Description: {description[:500] if description else 'No description available'}{transcript_text}"
                )
                
                citations.append({
                    "number": citation_number,
                    "type": "podcast",
                    "title": title,
                    "job_id": job_id,
                    "slug": podcast.get("slug") or job_id,
                    "episode_link": podcast.get("episode_link"),
                    "similarity_score": round(similarity, 3)
                })
                citation_number += 1

            for video in search_data.get("videos", [])[:max_context_items]:
                title = video.get("title", "Untitled Video")
                description = video.get("description", "")
                video_id = video.get("video_id") or video.get("id", "")
                similarity = video.get("similarity_score", 0)
                context_parts.append(
                    f"[{citation_number}] Video: {title}\n"
                    f"Description: {description[:500] if description else 'No description available'}"
                )
                citations.append({
                    "number": citation_number,
                    "type": "video",
                    "title": title,
                    "video_id": video_id,
                    "url": video.get("video_url") or video.get("url"),
                    "youtube_id": video.get("source_id") if video.get("source") == "youtube" else video.get("youtube_id"),
                    "similarity_score": round(similarity, 3),
                })
                citation_number += 1
            
            # Process GLMP processes (if available)
            for process in search_data.get("glmp_processes", [])[:max_context_items]:
                title = process.get("title", "Untitled Process")
                description = process.get("description", "")
                process_id = process.get("process_id") or process.get("id", "")
                similarity = process.get("similarity_score", 0)
                
                context_parts.append(
                    f"[{citation_number}] GLMP Process: {title}\n"
                    f"Description: {description[:500] if description else 'No description available'}"
                )
                
                citations.append({
                    "number": citation_number,
                    "type": "glmp_process",
                    "title": title,
                    "process_id": process_id,
                    "subcategory": process.get("subcategory"),
                    "process_type": process.get("processType") or process.get("process_type"),
                    "similarity_score": round(similarity, 3)
                })
                citation_number += 1
            
            # Process math processes (if available)
            for process in search_data.get("math_processes", [])[:max_context_items]:
                title = process.get("title", "Untitled Process")
                description = process.get("description", "")
                process_id = process.get("process_id") or process.get("id", "")
                similarity = process.get("similarity_score", 0)
                
                context_parts.append(
                    f"[{citation_number}] Math Process: {title}\n"
                    f"Description: {description[:500] if description else 'No description available'}"
                )
                
                citations.append({
                    "number": citation_number,
                    "type": "math_process",
                    "title": title,
                    "process_id": process_id,
                    "subcategory": process.get("subcategory"),
                    "process_type": process.get("processType") or process.get("process_type"),
                    "similarity_score": round(similarity, 3)
                })
                citation_number += 1
            
            # Process chemistry processes (if available)
            for process in search_data.get("chemistry_processes", [])[:max_context_items]:
                title = process.get("title", "Untitled Process")
                description = process.get("description", "")
                process_id = process.get("process_id") or process.get("id", "")
                similarity = process.get("similarity_score", 0)
                
                context_parts.append(
                    f"[{citation_number}] Chemistry Process: {title}\n"
                    f"Description: {description[:500] if description else 'No description available'}"
                )
                
                citations.append({
                    "number": citation_number,
                    "type": "chemistry_process",
                    "title": title,
                    "process_id": process_id,
                    "subcategory": process.get("subcategory"),
                    "process_type": process.get("processType") or process.get("process_type"),
                    "similarity_score": round(similarity, 3)
                })
                citation_number += 1

            # Process physics processes (if available)
            for process in search_data.get("physics_processes", [])[:max_context_items]:
                title = process.get("title", "Untitled Process")
                description = process.get("description", "")
                process_id = process.get("process_id") or process.get("id", "")
                similarity = process.get("similarity_score", 0)
                context_parts.append(
                    f"[{citation_number}] Physics Process: {title}\n"
                    f"Description: {description[:500] if description else 'No description available'}"
                )
                citations.append({
                    "number": citation_number,
                    "type": "physics_process",
                    "title": title,
                    "process_id": process_id,
                    "subcategory": process.get("subcategory"),
                    "process_type": process.get("processType") or process.get("process_type"),
                    "similarity_score": round(similarity, 3)
                })
                citation_number += 1

            # Process CS processes (if available)
            for process in search_data.get("computer_science_processes", [])[:max_context_items]:
                title = process.get("title", "Untitled Process")
                description = process.get("description", "")
                process_id = process.get("process_id") or process.get("id", "")
                similarity = process.get("similarity_score", 0)
                context_parts.append(
                    f"[{citation_number}] Computer Science Process: {title}\n"
                    f"Description: {description[:500] if description else 'No description available'}"
                )
                citations.append({
                    "number": citation_number,
                    "type": "computer_science_process",
                    "title": title,
                    "process_id": process_id,
                    "subcategory": process.get("subcategory"),
                    "process_type": process.get("processType") or process.get("process_type"),
                    "similarity_score": round(similarity, 3)
                })
                citation_number += 1

            # Process biology processes (if available)
            for process in search_data.get("biology_processes", [])[:max_context_items]:
                title = process.get("title") or process.get("name", "Untitled Process")
                description = process.get("description", "")
                process_id = process.get("process_id") or process.get("id", "")
                similarity = process.get("similarity_score", 0)
                context_parts.append(
                    f"[{citation_number}] Biology Process: {title}\n"
                    f"Description: {description[:500] if description else 'No description available'}"
                )
                citations.append({
                    "number": citation_number,
                    "type": "biology_process",
                    "title": title,
                    "process_id": process_id,
                    "subcategory": process.get("subcategory"),
                    "process_type": process.get("processType") or process.get("process_type"),
                    "similarity_score": round(similarity, 3)
                })
                citation_number += 1

            sources = citations if include_sources else []

            # No LLM: return retrieval-only response (snippets + citations) instead of failing.
            if not self.llm_available:
                tokens = _tokenize(question)
                if not citations:
                    answer = (
                        "I couldn't find relevant information in the knowledge base to answer this question.\n\n"
                        "Note: No chat model is configured, so the system is running in retrieval-only mode."
                    )
                else:
                    bullets: List[str] = []
                    for c in citations[:max_context_items]:
                        idx = (c.get("number") or 1) - 1
                        chunk = context_parts[idx] if 0 <= idx < len(context_parts) else ""
                        snippet = _extract_snippet(chunk, tokens)
                        bullets.append(f"- [{c.get('number')}] {c.get('title')}: {snippet}")
                    answer = (
                        "No chat model is configured, so I can't generate a synthesized answer.\n"
                        "Here are the most relevant items I found (with excerpts):\n\n"
                        + "\n".join(bullets)
                    )

                return {
                    "question": question,
                    "answer": answer,
                    "citations": citations,
                    "sources": sources,
                    "metadata": {
                        "model": "none",
                        "llm_provider": None,
                        "generated_at": datetime.utcnow().isoformat(),
                        "retrieval_method": retrieval_method,
                        "context_items_used": len(sources),
                        "question_scope_skipped_content_types": search_data.get("question_scope_skipped_content_types", []),
                    },
                }
            
            if not context_parts:
                return {
                    "question": question,
                    "answer": "I couldn't find relevant information in the knowledge base to answer this question. Please try rephrasing or asking about a different topic.",
                    "citations": [],
                    "sources": [],
                    "counts": search_data.get("counts", {}),
                    "metadata": {
                        "context_items_used": 0,
                        "retrieval_method": retrieval_method,
                        "model": self.model_name,
                        "question_scope_skipped_content_types": search_data.get("question_scope_skipped_content_types", []),
                    }
                }
            
            # Step 3: Format context for LLM
            context = "\n\n".join(context_parts)
            
            # Step 4: Generate answer with context
            prompt = f"""You are a scientific research assistant helping to answer questions based on a knowledge base of research papers, podcasts, and biological processes.

Use ONLY the provided context to answer the question. If the context doesn't contain enough information to fully answer the question, say so explicitly.

When referencing information from the context, cite sources using [1], [2], etc. corresponding to the numbered citations.

Question: {question}

Context from knowledge base:
{context}

Answer (with citations):"""

            structured_logger.info("Generating RAG answer",
                                  question=question[:100],
                                  context_items=len(context_parts))
            
            answer_text = self._generate_answer(prompt)

            # Step 5: Format response
            result = {
                "question": question,
                "answer": answer_text,
                "citations": citations if include_sources else [],
                # Sources should be a list so the API can accurately report context usage.
                "sources": citations if include_sources else [],
                "counts": search_data.get("counts", {}),
                "metadata": {
                    "context_items_used": len(context_parts),
                    "retrieval_method": retrieval_method,
                    "model": self.model_name,
                    "llm_provider": self.llm_provider,
                    "generated_at": datetime.utcnow().isoformat(),
                    "question_scope_skipped_content_types": search_data.get("question_scope_skipped_content_types", []),
                }
            }
            
            structured_logger.info("RAG answer generated successfully",
                                  question=question[:100],
                                  answer_length=len(answer_text),
                                  citations=len(citations))
            
            return result
            
        except Exception as e:
            structured_logger.error("Error in RAG question answering",
                                  question=question[:100] if question else None,
                                  error=str(e))
            return {
                "error": f"Failed to generate answer: {str(e)}",
                "question": question,
                "answer": None,
                "citations": [],
                "sources": []
            }
    
    def format_answer_with_citations(self, answer: str, citations: List[Dict]) -> str:
        """
        Format answer with properly formatted citations.
        
        Args:
            answer: Answer text with [1], [2] citation markers
            citations: List of citation dictionaries
        
        Returns:
            Formatted answer with citation details
        """
        if not citations:
            return answer
        
        # Add citation details at the end
        citation_section = "\n\n**Sources:**\n"
        for citation in citations:
            citation_type = citation.get("type", "unknown")
            title = citation.get("title", "Untitled")
            number = citation.get("number", 0)
            
            if citation_type == "paper":
                doi = citation.get("doi", "")
                citation_section += f"{number}. {title}"
                if doi:
                    citation_section += f" (DOI: {doi})"
                citation_section += "\n"
            elif citation_type == "podcast":
                citation_section += f"{number}. Podcast: {title}\n"
            elif citation_type == "glmp_process":
                citation_section += f"{number}. Process: {title}\n"
        
        return answer + citation_section


# Singleton instance
_rag_service: Optional[RAGService] = None


def get_rag_service():
    """
    Get or create the singleton RAG service instance.

    IMPORTANT:
    The public `/api/rag/answer` endpoint relies on the retrieval orchestration implemented
    by `RAGService` (vector/keyword retrieval + context formatting + optional generation).
    Provider-specific RAG classes (e.g., `OpenAIRAGService`) implement a different interface
    (`answer_question(question, context, ...)`) and cannot be returned here without an
    adapter layer, otherwise the endpoint will 500 at runtime.

    Returns:
        `RAGService` singleton
    """
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service


