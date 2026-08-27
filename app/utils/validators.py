"""
Request validation and payload checking utilities.
"""

from typing import Tuple, Optional, Dict, Any
from .helpers import sanitize_text

MAX_MESSAGE_LENGTH = 500
MIN_MESSAGE_LENGTH = 1


def validate_chat_payload(data: Any) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
    """
    Validates incoming POST /chat and /api/chat payloads.
    
    Returns:
        (is_valid: bool, error_message: Optional[str], cleaned_data: Optional[Dict])
    """
    if not isinstance(data, dict):
        return False, "Invalid payload format. Expected a JSON object.", None

    raw_message = data.get('message')
    
    if raw_message is None:
        return False, "Missing required field: 'message'.", None

    if not isinstance(raw_message, str):
        return False, "Field 'message' must be a string.", None

    clean_message = sanitize_text(raw_message)

    if len(clean_message) < MIN_MESSAGE_LENGTH:
        return False, "Message cannot be empty.", None

    if len(clean_message) > MAX_MESSAGE_LENGTH:
        return False, f"Message exceeds maximum allowed length of {MAX_MESSAGE_LENGTH} characters.", None

    session_id = data.get('session_id')
    if session_id is not None and not isinstance(session_id, str):
        session_id = str(session_id)
        
    mode = data.get('mode', 'auto')
    if mode not in ('auto', 'rule_only', 'ai_only'):
        mode = 'auto'

    cleaned_data = {
        'message': clean_message,
        'session_id': session_id or 'default_session',
        'mode': mode
    }

    return True, None, cleaned_data
