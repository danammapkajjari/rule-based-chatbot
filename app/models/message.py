"""
Data Models for Chat Messages and Payloads
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Dict, Any, List


class SenderEnum(str, Enum):
    USER = "user"
    BOT = "bot"
    SYSTEM = "system"


class MessageTypeEnum(str, Enum):
    TEXT = "text"
    CODE = "code"
    SUGGESTION = "suggestion"
    ERROR = "error"


@dataclass
class ChatMessage:
    """Represents a single message in the conversation history."""
    sender: SenderEnum
    text: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    intent: Optional[str] = None
    category: Optional[str] = None
    confidence: float = 1.0
    source: str = "rule_engine"
    msg_type: MessageTypeEnum = MessageTypeEnum.TEXT
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "sender": self.sender.value if isinstance(self.sender, SenderEnum) else self.sender,
            "text": self.text,
            "timestamp": self.timestamp.isoformat(),
            "intent": self.intent,
            "category": self.category,
            "confidence": self.confidence,
            "source": self.source,
            "msg_type": self.msg_type.value if isinstance(self.msg_type, MessageTypeEnum) else self.msg_type,
            "metadata": self.metadata
        }


@dataclass
class ChatResponse:
    """Standardized Bot response payload."""
    response: str
    intent: str = "general"
    category: str = "general"
    confidence: float = 1.0
    source: str = "rule_engine"
    suggestions: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "response": self.response,
            "intent": self.intent,
            "category": self.category,
            "confidence": self.confidence,
            "source": self.source,
            "suggestions": self.suggestions,
            "metadata": self.metadata
        }
