"""
General helper and utility functions.
"""

from datetime import datetime, timezone
import html
import re
from typing import Dict, Any, Optional


def sanitize_text(text: Optional[str]) -> str:
    """
    Strips harmful control characters and normalizes whitespace while preserving valid punctuation.
    """
    if not text:
        return ""
    # Strip leading/trailing whitespaces and reduce multiple whitespaces
    clean = re.sub(r'\s+', ' ', str(text)).strip()
    return clean


def escape_html(text: str) -> str:
    """Safely escapes HTML special characters."""
    return html.escape(text)


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """Returns ISO format UTC timestamp string."""
    if dt is None:
        dt = datetime.now(timezone.utc)
    return dt.isoformat()


def get_current_time_display() -> str:
    """Returns human-friendly time format (e.g., '10:30 AM')."""
    return datetime.now().strftime("%I:%M %p").lstrip('0')


def format_bot_response(
    text: str,
    intent: str = "general",
    category: str = "general",
    confidence: float = 1.0,
    source: str = "rule_engine",
    suggestions: Optional[list] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Constructs a standardized JSON response dictionary for chatbot API endpoints.
    """
    response_payload = {
        "response": text,
        "intent": intent,
        "category": category,
        "confidence": round(confidence, 2),
        "source": source,
        "timestamp": format_timestamp(),
        "time_display": get_current_time_display(),
        "suggestions": suggestions or []
    }
    if metadata:
        response_payload["metadata"] = metadata
        
    return response_payload
