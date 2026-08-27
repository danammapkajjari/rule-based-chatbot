"""
NLP Processing Service
Handles text normalization, intent classification, sentiment analysis, and entity extraction.
"""

import re
from typing import Dict, Any, Optional, List, Tuple
from ..utils.logger import get_logger

logger = get_logger("rulebot.services.nlp")


class NLPService:
    """
    Lightweight, high-speed deterministic NLP service for tokenization, intent recognition, and entity extraction.
    """

    # Intent regex patterns
    INTENT_PATTERNS = {
        "name_statement": [
            r"\b(?:my name is|i am|i'm|call me)\s+([a-zA-Z]{2,20})\b",
            r"\b(?:this is)\s+([a-zA-Z]{2,20})\b"
        ],
        "name_query": [
            r"\b(?:what is my name|who am i|do you know my name|what'?s my name)\b"
        ],
        "greeting": [
            r"\b(hello|hi|hey|greetings|howdy|holla|namaste|good\s*(morning|afternoon|evening))\b"
        ],
        "gratitude": [
            r"\b(thank you|thanks|thx|appreciate it|much obliged)\b"
        ],
        "farewell": [
            r"\b(bye|goodbye|see you|take care|farewell|cya)\b"
        ],
        "help": [
            r"\b(help|commands|capabilities|what can you do|how do you work)\b"
        ]
    }

    # Lexicon for simple sentiment analysis
    POSITIVE_WORDS = {
        "good", "great", "awesome", "excellent", "amazing", "love", "like", 
        "cool", "fantastic", "wonderful", "happy", "helpful", "best", "nice"
    }
    NEGATIVE_WORDS = {
        "bad", "terrible", "awful", "horrible", "hate", "dislike", "worst", 
        "sad", "angry", "annoyed", "useless", "broken", "fail", "slow"
    }

    # Recognized tech entities
    TECH_ENTITIES = {
        "flask", "python", "javascript", "js", "html", "css", "jinja", 
        "git", "github", "api", "rest", "json", "oop", "sql", "nosql", "nlp"
    }

    def normalize(self, text: str) -> str:
        """Lowercases, removes special characters, and normalizes whitespace."""
        if not text:
            return ""
        # Lowercase
        lowered = text.lower().strip()
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', lowered)
        return normalized

    def tokenize(self, text: str) -> List[str]:
        """Splits text into words/tokens stripped of punctuation."""
        clean = re.sub(r'[^\w\s]', '', text.lower())
        return [w for w in clean.split() if w]

    def detect_intent(self, text: str) -> Tuple[str, float]:
        """
        Classifies intent based on syntactic patterns.
        
        Returns:
            (intent_name, confidence)
        """
        norm_text = self.normalize(text)
        
        for intent, patterns in self.INTENT_PATTERNS.items():
            for pat in patterns:
                if re.search(pat, norm_text, re.IGNORECASE):
                    return intent, 0.95
                    
        if norm_text.endswith("?"):
            return "question", 0.70

        return "general", 0.50

    def extract_name_entity(self, text: str) -> Optional[str]:
        """Extracts user name if the user states their name."""
        for pat in self.INTENT_PATTERNS["name_statement"]:
            match = re.search(pat, text, re.IGNORECASE)
            if match:
                extracted = match.group(1).strip()
                # Ignore common words that might be caught
                if extracted.lower() not in {"a", "an", "the", "user", "bot", "rulebot", "coding", "here", "ready"}:
                    return extracted.capitalize()
        return None

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """Extracts named entities (Name, Tech topics)."""
        tokens = set(self.tokenize(text))
        
        matched_tech = list(tokens.intersection(self.TECH_ENTITIES))
        user_name = self.extract_name_entity(text)
        
        return {
            "name": user_name,
            "tech_topics": matched_tech
        }

    def analyze_sentiment(self, text: str) -> Tuple[str, float]:
        """
        Evaluates sentiment polarity (positive, neutral, negative).
        
        Returns:
            (sentiment_label, score: float between -1.0 and 1.0)
        """
        tokens = set(self.tokenize(text))
        pos_count = len(tokens.intersection(self.POSITIVE_WORDS))
        neg_count = len(tokens.intersection(self.NEGATIVE_WORDS))
        
        if pos_count > neg_count:
            score = round(pos_count / (pos_count + neg_count + 2), 2)
            return "positive", score
        elif neg_count > pos_count:
            score = round(-neg_count / (pos_count + neg_count + 2), 2)
            return "negative", score
        else:
            return "neutral", 0.0

    def process_message(self, text: str) -> Dict[str, Any]:
        """Runs full NLP pipeline and returns extracted semantic metadata."""
        normalized = self.normalize(text)
        intent, intent_confidence = self.detect_intent(text)
        entities = self.extract_entities(text)
        sentiment, sentiment_score = self.analyze_sentiment(text)
        
        return {
            "original": text,
            "normalized": normalized,
            "tokens": self.tokenize(text),
            "intent": intent,
            "intent_confidence": intent_confidence,
            "entities": entities,
            "sentiment": sentiment,
            "sentiment_score": sentiment_score
        }
