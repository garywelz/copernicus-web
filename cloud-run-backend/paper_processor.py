"""
Research Paper Processor for Google Gemini Integration
Adapted from copernicus_backup/src/services/paperProcessor.ts
"""

import asyncio
import json
from json_reply import StructuredReplyError, parse_json_reply

# The fields the analysis prompt asks for; the reply must carry every one, typed (#274)
PAPER_ANALYSIS_FIELDS = {"summary": str, "key_findings": list, "significance": list, "interdisciplinary_connections": list,
                         "implications": list, "methodology_analysis": str, "future_research_directions": list,
                         "confidence_score": (int, float)}
import time
import hashlib
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime, timedelta
import os

PAPER_ANALYSIS_MAX_OUTPUT_TOKENS = 8192   # explicit for one paper analysis (#274); a reply cut off at the limit raises

# Cache duration in seconds (24 hours)
CACHE_DURATION = 24 * 60 * 60

# Global cache for analysis results
analysis_cache: Dict[str, Dict[str, Any]] = {}

@dataclass
class ResearchPaper:
    """Research paper data structure"""
    title: str
    authors: List[str]
    content: str
    abstract: Optional[str] = None
    doi: Optional[str] = None
    publication_date: Optional[str] = None
    journal: Optional[str] = None
    keywords: Optional[List[str]] = None

@dataclass
class AnalyzeOptions:
    """Analysis options for paper processing"""
    focus_areas: List[str]
    analysis_depth: str = "comprehensive"  # basic, detailed, comprehensive
    include_citations: bool = True
    significance_analysis: bool = True
    interdisciplinary_connections: bool = True

@dataclass
class PaperAnalysis:
    """Analysis result structure"""
    summary: str
    key_findings: List[str]
    significance: List[str]  # what the paper changes in how we see the question, as far as it supports (may be empty)
    interdisciplinary_connections: List[str]
    implications: List[str]
    citations: List[str]
    methodology_analysis: str
    future_research_directions: List[str]
    confidence_score: float
    # True when the model's answer could not be parsed and the fields hold placeholder text instead of an analysis.
    # The research integrator drops such a paper before generation (the placeholder must never reach a prompt).
    analysis_failed: bool = False

    @property
    def paradigm_shifts(self) -> List[str]:
        """Read-only alias for the older generation paths that still use this name; it holds the neutral significance notes."""
        return self.significance


def validate_paper(paper: ResearchPaper) -> None:
    """Validates a research paper object"""
    if not paper.title or not isinstance(paper.title, str):
        raise ValueError("Paper must have a valid title")
    if not paper.authors or not isinstance(paper.authors, list) or len(paper.authors) == 0:
        raise ValueError("Paper must have at least one author")
    if not paper.content or not isinstance(paper.content, str):
        raise ValueError("Paper must have content")

def generate_cache_key(paper: ResearchPaper, options: AnalyzeOptions) -> str:
    """Generates a cache key for a paper and options combination"""
    key_data = f"{paper.title}-{json.dumps(options.__dict__, sort_keys=True)}"
    return hashlib.md5(key_data.encode()).hexdigest()

def is_cache_valid(cache_entry: Dict[str, Any]) -> bool:
    """Checks if a cached analysis is still valid"""
    return time.time() - cache_entry["timestamp"] < CACHE_DURATION

def cleanup_cache() -> None:
    """Clears expired entries from the analysis cache"""
    current_time = time.time()
    expired_keys = [
        key for key, entry in analysis_cache.items()
        if current_time - entry["timestamp"] >= CACHE_DURATION
    ]
    for key in expired_keys:
        del analysis_cache[key]
    print(f"🧹 Cleaned up {len(expired_keys)} expired cache entries")

async def analyze_paper_with_gemini(paper: ResearchPaper, options: AnalyzeOptions, api_key: str) -> PaperAnalysis:
    """Analyze research paper using Google Gemini"""
    
    # One model, explicit settings (output limit, thinking), reply checked: gemini_model.generate_rest (#274). No fallback model.
    from gemini_model import generate_rest
    
    # Create comprehensive analysis prompt
    prompt = f"""
You are a careful science communicator. Read this research paper and report what it actually shows, in plain, neutral language.

**Paper Title:** {paper.title}
**Authors:** {', '.join(paper.authors)}
**Abstract:** {paper.abstract or 'Not provided'}
**Content:** {paper.content[:8000]}  # Limit content for API

**Analysis Focus Areas:** {', '.join(options.focus_areas)}

Please provide the analysis in the following JSON format:

{{
    "summary": "What the paper did and found, in plain terms",
    "key_findings": ["3-5 specific findings the paper reports, with its numbers where it gives them"],
    "significance": ["What this changes in how we see the question, as far as the paper itself supports; an empty list if the paper claims nothing of the kind"],
    "interdisciplinary_connections": ["Connections to other fields that the paper itself makes or clearly implies"],
    "implications": ["Implications the paper itself states"],
    "methodology_analysis": "How the study was done, and the limits it states",
    "future_research_directions": ["Directions the paper itself suggests"],
    "confidence_score": 0.85
}}

Rules:
1. Describe only what the title, abstract and content state. Do not add claims, numbers or importance that they do not state.
2. Use plain, neutral wording. No promotional or superlative language.
3. If the text gives little detail on a point, say less or leave the list empty rather than guess.
"""

    try:
        print(f"🔄 Analyzing paper with Google Gemini: {paper.title[:50]}...")
        
        # A failed, cut-off, blocked or empty reply raises GeminiReplyError here; nothing partial is parsed
        response_text = await asyncio.to_thread(generate_rest, prompt, api_key, caller="paper_processor",
                                                max_output_tokens=PAPER_ANALYSIS_MAX_OUTPUT_TOKENS, temperature=0.7, json_mode=True)
            
        # Strict (json_reply, #274; Codex review 6301014915): every field the prompt asks for, typed; a malformed, cut-off or incomplete
        # reply raises StructuredReplyError naming the caller. No analysis is built from raw text and no field is defaulted.
        analysis_data = parse_json_reply(response_text, caller="paper_processor", required=PAPER_ANALYSIS_FIELDS)
        for name, kind in PAPER_ANALYSIS_FIELDS.items():
            if kind is list and not all(isinstance(x, str) for x in analysis_data[name]):
                raise StructuredReplyError(f"paper_processor: every item of {name!r} must be a string")
        analysis = PaperAnalysis(
            summary=analysis_data["summary"],
            key_findings=analysis_data["key_findings"],
            significance=analysis_data["significance"],
            interdisciplinary_connections=analysis_data["interdisciplinary_connections"],
            implications=analysis_data["implications"],
            citations=[],  # gap 3 fix 1 (C2): never keep a model-written citation string
            methodology_analysis=analysis_data["methodology_analysis"],
            future_research_directions=analysis_data["future_research_directions"],
            confidence_score=float(analysis_data["confidence_score"]),
        )
        
        print(f"✅ Paper analysis completed with confidence: {analysis.confidence_score}")
        return analysis
        
    except Exception as e:
        print(f"❌ Error analyzing paper with Gemini: {e}")
        raise Exception(f"Paper analysis failed: {str(e)}")

async def process_paper(paper: ResearchPaper, options: AnalyzeOptions, api_key: str) -> PaperAnalysis:
    """
    Main paper processing function with caching
    Adapted from copernicus_backup paperProcessor.ts
    """
    try:
        # Validate input
        validate_paper(paper)
        
        # Check cache first
        cache_key = generate_cache_key(paper, options)
        cached_result = analysis_cache.get(cache_key)
        
        if cached_result and is_cache_valid(cached_result):
            print("📋 Using cached analysis")
            return PaperAnalysis(**cached_result["analysis"])
        
        # Clean up expired cache entries
        cleanup_cache()
        
        # Perform new analysis
        print("🔬 Starting new paper analysis with Google Gemini")
        analysis = await analyze_paper_with_gemini(paper, options, api_key)
        
        # Cache the result
        analysis_cache[cache_key] = {
            "analysis": analysis.__dict__,
            "timestamp": time.time()
        }
        
        print("💾 Analysis cached successfully")
        return analysis
        
    except Exception as e:
        print(f"❌ Error processing paper: {e}")
        raise Exception(f"Paper processing failed: {str(e)}")

def format_citation(paper: ResearchPaper, style: str = "APA") -> str:
    """Format citation for the research paper"""
    if style.upper() == "APA":
        authors_str = ", ".join(paper.authors[:3])  # Limit to first 3 authors
        if len(paper.authors) > 3:
            authors_str += " et al."
        
        year = paper.publication_date[:4] if paper.publication_date else "n.d."
        
        citation = f"{authors_str} ({year}). {paper.title}."
        
        if paper.journal:
            citation += f" {paper.journal}."
        
        if paper.doi:
            citation += f" https://doi.org/{paper.doi}"
        
        return citation
    
    # Default to simple format
    return f"{', '.join(paper.authors)} - {paper.title}"

# Initialize cache cleanup (run periodically in production)
def start_cache_cleanup():
    """Start periodic cache cleanup - call this in production"""
    import threading
    import time
    
    def cleanup_worker():
        while True:
            time.sleep(CACHE_DURATION)
            cleanup_cache()
    
    cleanup_thread = threading.Thread(target=cleanup_worker, daemon=True)
    cleanup_thread.start()
    print("🧹 Started cache cleanup worker")
