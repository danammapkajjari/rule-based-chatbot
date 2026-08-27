"""
Unit tests for the RuleEngine service.
"""

from app.services.rule_engine import RuleEngine


def test_rule_engine_loading():
    """Verify that rules and categories are loaded properly."""
    engine = RuleEngine()
    assert len(engine.rules) > 10
    assert len(engine.categories) > 0
    assert "greetings" in engine.categories
    assert "web_dev" in engine.categories
    assert "python_flask" in engine.categories


def test_greeting_rule_matching():
    """Verify matching of greetings."""
    engine = RuleEngine()
    greetings = ["hello", "Hi", "HEY", "Good morning", "Greetings"]
    for g in greetings:
        rule, resp, conf, intent, cat, suggestions = engine.match_rule(g)
        assert rule is not None
        assert intent == "greeting"
        assert "RuleBot" in resp
        assert conf > 0.8


def test_tech_rule_matching():
    """Verify matching of tech rules (Flask, HTML, CSS, JavaScript, OOP)."""
    engine = RuleEngine()

    # Flask
    rule, resp, conf, intent, cat, _ = engine.match_rule("Tell me about Flask framework")
    assert rule is not None
    assert "Flask" in resp

    # HTML
    rule, resp, conf, intent, cat, _ = engine.match_rule("what is html?")
    assert rule is not None
    assert "HTML" in resp

    # CSS
    rule, resp, conf, intent, cat, _ = engine.match_rule("explain css")
    assert rule is not None
    assert "CSS" in resp

    # JavaScript
    rule, resp, conf, intent, cat, _ = engine.match_rule("what is javascript?")
    assert rule is not None
    assert "JavaScript" in resp


def test_rule_fallback_on_unknown():
    """Verify fallback response on unrecognized queries."""
    engine = RuleEngine()
    rule, resp, conf, intent, cat, suggestions = engine.match_rule("quantum entanglement superluminal tachyons")
    assert rule is None
    assert conf == 0.0
    assert intent == "fallback"
    assert len(suggestions) > 0


def test_search_rules():
    """Verify search filter functionality."""
    engine = RuleEngine()
    results = engine.search_rules("flask")
    assert len(results) >= 1
    assert any("flask" in r['id'].lower() or "flask" in r['response'].lower() for r in results)
