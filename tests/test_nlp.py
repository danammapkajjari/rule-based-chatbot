"""
Unit tests for NLPService and MemoryService.
"""

from app.services.nlp_service import NLPService
from app.services.memory_service import MemoryService


def test_nlp_intent_detection():
    """Verify NLP intent classification."""
    nlp = NLPService()
    
    intent, conf = nlp.detect_intent("Hello RuleBot!")
    assert intent == "greeting"

    intent, conf = nlp.detect_intent("Thank you very much")
    assert intent == "gratitude"

    intent, conf = nlp.detect_intent("Goodbye see you tomorrow")
    assert intent == "farewell"

    intent, conf = nlp.detect_intent("My name is Alice")
    assert intent == "name_statement"

    intent, conf = nlp.detect_intent("What is my name?")
    assert intent == "name_query"


def test_nlp_entity_extraction():
    """Verify name extraction and tech keyword detection."""
    nlp = NLPService()
    
    entities = nlp.extract_entities("My name is John and I want to learn Flask and Python")
    assert entities["name"] == "John"
    assert "flask" in entities["tech_topics"]
    assert "python" in entities["tech_topics"]


def test_nlp_sentiment_analysis():
    """Verify sentiment polarity evaluation."""
    nlp = NLPService()
    
    sentiment, score = nlp.analyze_sentiment("This chatbot is amazing and wonderful!")
    assert sentiment == "positive"
    assert score > 0

    sentiment, score = nlp.analyze_sentiment("This is terrible, horrible, and slow.")
    assert sentiment == "negative"
    assert score < 0


def test_memory_service_name_retention():
    """Verify conversation memory stores and recalls user names."""
    memory = MemoryService()
    session_id = "test_user_session_1"

    # Step 1: User asks for name before setting
    resp1 = memory.check_memory_intent(session_id, "name_query", {})
    assert "don't think you've told me your name" in resp1

    # Step 2: User sets name
    resp2 = memory.check_memory_intent(session_id, "name_statement", {"name": "Bob"})
    assert "Bob" in resp2
    session = memory.get_or_create_session(session_id)
    assert session.user_name == "Bob"

    # Step 3: User asks for name after setting
    resp3 = memory.check_memory_intent(session_id, "name_query", {})
    assert "Your name is **Bob**" in resp3


def test_memory_clear():
    """Verify clearing session history."""
    memory = MemoryService()
    session_id = "session_to_clear"
    memory.store_user_message(session_id, "Hello")
    memory.store_bot_message(session_id, "Hi there")

    assert len(memory.get_history(session_id)) == 2
    cleared = memory.clear_session(session_id)
    assert cleared is True
    assert len(memory.get_history(session_id)) == 0
