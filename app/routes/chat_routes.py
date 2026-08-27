"""
Chat API Routes Blueprint
Handles message processing, rule exploration, suggestions, feedback, and session memory management.
"""

import time
from flask import Blueprint, request, jsonify, current_app
from ..utils.validators import validate_chat_payload
from ..utils.helpers import format_bot_response
from ..utils.logger import get_logger

logger = get_logger("rulebot.routes.chat")
chat_bp = Blueprint('chat', __name__)


def process_chat_message(user_message: str, session_id: str, mode: str = "auto"):
    """
    Core message processing pipeline:
    1. Memory check (Names, Context)
    2. NLP Intent & Entity extraction
    3. Rule Engine matching
    4. Optional Gemini AI Fallback
    5. Memory recording & Response formatting
    """
    rule_engine = current_app.extensions['rule_engine']
    nlp_service = current_app.extensions['nlp_service']
    memory_service = current_app.extensions['memory_service']
    gemini_service = current_app.extensions.get('gemini_service')

    # Record user message in session memory
    memory_service.store_user_message(session_id, user_message)

    # 1. NLP Processing
    nlp_result = nlp_service.process_message(user_message)
    intent = nlp_result['intent']
    entities = nlp_result['entities']

    # 2. Check Memory-driven intent (e.g., Name Recall)
    memory_response = memory_service.check_memory_intent(session_id, intent, entities)
    if memory_response:
        memory_service.store_bot_message(
            session_id, memory_response, intent=intent, category="memory", confidence=1.0, source="memory_service"
        )
        return format_bot_response(
            text=memory_response,
            intent=intent,
            category="memory",
            confidence=1.0,
            source="memory_service",
            suggestions=["What can you do?", "What is Flask?", "Tell me a joke"],
            metadata={"nlp": nlp_result}
        )

    # 3. Rule Matching
    matched_rule, rule_text, confidence, rule_intent, category, suggestions = rule_engine.match_rule(user_message)

    if matched_rule is not None and mode != "ai_only":
        # Rule matched successfully
        memory_service.store_bot_message(
            session_id, rule_text, intent=rule_intent, category=category, confidence=confidence, source="rule_engine"
        )
        return format_bot_response(
            text=rule_text,
            intent=rule_intent,
            category=category,
            confidence=confidence,
            source="rule_engine",
            suggestions=suggestions,
            metadata={"rule_id": matched_rule.id, "nlp": nlp_result}
        )

    # 4. Fallback: Check if Gemini AI is available
    if gemini_service and gemini_service.is_available() and mode != "rule_only":
        history = memory_service.get_history(session_id)
        ai_response, success = gemini_service.generate_response(user_message, history=history)
        if success and ai_response:
            memory_service.store_bot_message(
                session_id, ai_response, intent="ai_generation", category="gemini_ai", confidence=0.9, source="gemini_ai"
            )
            return format_bot_response(
                text=ai_response,
                intent="ai_generation",
                category="gemini_ai",
                confidence=0.9,
                source="gemini_ai",
                suggestions=rule_engine.default_suggestions,
                metadata={"nlp": nlp_result}
            )

    # 5. Local Rule Fallback
    memory_service.store_bot_message(
        session_id, rule_text, intent="fallback", category="fallback", confidence=0.0, source="rule_engine"
    )
    return format_bot_response(
        text=rule_text,
        intent="fallback",
        category="fallback",
        confidence=0.0,
        source="rule_engine",
        suggestions=suggestions,
        metadata={"nlp": nlp_result}
    )


@chat_bp.route('/chat', methods=['POST'])
@chat_bp.route('/api/chat', methods=['POST'])
def chat():
    """
    Main Chat API Endpoint.
    Accepts JSON: { "message": "user input", "session_id": "optional_id", "mode": "auto" }
    """
    # Accept JSON or form data
    data = request.get_json(silent=True)
    if not data and request.form:
        data = request.form.to_dict()

    is_valid, error_msg, cleaned_data = validate_chat_payload(data)
    if not is_valid:
        return jsonify({"error": error_msg, "response": error_msg}), 400

    user_message = cleaned_data['message']
    session_id = cleaned_data['session_id']
    mode = cleaned_data['mode']

    # Process response
    response_payload = process_chat_message(user_message, session_id, mode)

    # Optional typing simulation delay
    delay = current_app.config.get('SIMULATE_TYPING_DELAY', 0.0)
    if delay > 0:
        time.sleep(delay)

    return jsonify(response_payload), 200


@chat_bp.route('/api/rules', methods=['GET'])
def get_rules():
    """
    Returns available rules for Rule Explorer modal.
    Optional query params: ?category=web_dev or ?q=flask
    """
    rule_engine = current_app.extensions['rule_engine']
    category = request.args.get('category')
    query = request.args.get('q')

    if query:
        rules = rule_engine.search_rules(query)
    elif category:
        rules = rule_engine.get_rules_by_category(category)
    else:
        rules = rule_engine.get_all_rules()

    categories = rule_engine.get_categories()
    return jsonify({
        "total": len(rules),
        "rules": rules,
        "categories": categories
    }), 200


@chat_bp.route('/api/categories', methods=['GET'])
def get_categories():
    """Returns list of categories."""
    rule_engine = current_app.extensions['rule_engine']
    return jsonify({
        "categories": rule_engine.get_categories()
    }), 200


@chat_bp.route('/api/suggestions', methods=['GET'])
def get_suggestions():
    """Returns categorized suggestions for dynamic pill chips."""
    rule_engine = current_app.extensions['rule_engine']
    categorized = {}
    for cat in rule_engine.get_categories():
        cat_id = cat['id']
        suggestions = rule_engine.get_suggestions_for_category(cat_id)
        if suggestions:
            categorized[cat_id] = {
                "name": cat['name'],
                "icon": cat['icon'],
                "suggestions": suggestions
            }
    return jsonify({
        "default": rule_engine.default_suggestions,
        "categories": categorized
    }), 200


@chat_bp.route('/api/history', methods=['GET'])
@chat_bp.route('/api/chat/history', methods=['GET'])
def get_history():
    """Returns conversation history for a given session."""
    session_id = request.args.get('session_id', 'default_session')
    memory_service = current_app.extensions['memory_service']
    history = memory_service.get_history(session_id)
    return jsonify({
        "session_id": session_id,
        "message_count": len(history),
        "history": history
    }), 200


@chat_bp.route('/api/clear', methods=['POST'])
@chat_bp.route('/api/chat/clear', methods=['POST'])
def clear_history():
    """Clears conversation history for the session."""
    data = request.get_json(silent=True) or {}
    session_id = data.get('session_id', 'default_session')
    memory_service = current_app.extensions['memory_service']
    cleared = memory_service.clear_session(session_id)
    return jsonify({
        "success": cleared,
        "message": "Chat history cleared successfully."
    }), 200


@chat_bp.route('/api/feedback', methods=['POST'])
def record_feedback():
    """Records message feedback (positive/negative)."""
    data = request.get_json(silent=True) or {}
    feedback_type = data.get('type')  # 'helpful' or 'unhelpful'
    message_id = data.get('message_id')
    user_query = data.get('query')

    logger.info(f"Feedback recorded: {feedback_type} for query: '{user_query}' (ID: {message_id})")
    return jsonify({
        "success": True,
        "message": "Thank you for your feedback!"
    }), 200
