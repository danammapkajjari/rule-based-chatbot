"""
Integration tests for Flask API endpoints.
"""

import json


def test_home_page(client):
    """Verify that the home page renders with status 200."""
    response = client.get('/')
    assert response.status_code == 200
    assert b"RuleBot" in response.data


def test_health_check(client):
    """Verify health check endpoint returns 200 and healthy status."""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert data["service"] == "RuleBot"


def test_api_info(client):
    """Verify /api/info returns rule count and features."""
    response = client.get('/api/info')
    assert response.status_code == 200
    data = response.get_json()
    assert data["name"] == "RuleBot"
    assert data["rules_count"] > 10


def test_chat_endpoint_valid_greeting(client):
    """Verify POST /chat responds correctly to greeting."""
    response = client.post(
        '/chat',
        data=json.dumps({"message": "Hello"}),
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.get_json()
    assert "response" in data
    assert "RuleBot" in data["response"]
    assert data["intent"] == "greeting"


def test_chat_endpoint_tech_query(client):
    """Verify POST /api/chat responds correctly to tech queries."""
    response = client.post(
        '/api/chat',
        data=json.dumps({"message": "Tell me about Flask", "session_id": "test_sess"}),
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.get_json()
    assert "Flask" in data["response"]
    assert data["category"] == "python_flask"


def test_chat_endpoint_empty_payload(client):
    """Verify 400 Bad Request on empty payload."""
    response = client.post(
        '/chat',
        data=json.dumps({}),
        content_type='application/json'
    )
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


def test_chat_endpoint_missing_message(client):
    """Verify 400 Bad Request when 'message' is missing."""
    response = client.post(
        '/chat',
        data=json.dumps({"wrong_key": "test"}),
        content_type='application/json'
    )
    assert response.status_code == 400


def test_rules_explorer_endpoint(client):
    """Verify /api/rules endpoint returns rule listing."""
    response = client.get('/api/rules')
    assert response.status_code == 200
    data = response.get_json()
    assert "rules" in data
    assert "categories" in data
    assert data["total"] > 0


def test_suggestions_endpoint(client):
    """Verify /api/suggestions returns dynamic suggestions."""
    response = client.get('/api/suggestions')
    assert response.status_code == 200
    data = response.get_json()
    assert "default" in data
    assert len(data["default"]) > 0


def test_clear_history_endpoint(client):
    """Verify POST /api/clear successfully resets session history."""
    response = client.post(
        '/api/clear',
        data=json.dumps({"session_id": "test_session_clear"}),
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True


def test_feedback_endpoint(client):
    """Verify POST /api/feedback records user feedback."""
    response = client.post(
        '/api/feedback',
        data=json.dumps({"type": "helpful", "query": "what is flask"}),
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
