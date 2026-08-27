"""
Rule Engine Data Models and Schemas
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class RuleDefinition:
    """Represents a rule definition for keyword and regex matching."""
    id: str
    category: str
    patterns: List[str]
    response: str
    intent: str = "general"
    confidence: float = 1.0
    examples: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "category": self.category,
            "patterns": self.patterns,
            "response": self.response,
            "intent": self.intent,
            "confidence": self.confidence,
            "examples": self.examples,
            "tags": self.tags,
            "suggestions": self.suggestions
        }


@dataclass
class CategoryDefinition:
    """Represents a category grouping for knowledge base rules."""
    id: str
    name: str
    description: str
    icon: str
    color: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "color": self.color
        }
