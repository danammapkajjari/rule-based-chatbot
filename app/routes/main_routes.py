"""
Main Web Routes Blueprint
Handles root page rendering, health checks, and system info.
"""

import time
from datetime import datetime, timezone
from flask import Blueprint, render_template, jsonify, current_app

main_bp = Blueprint('main', __name__)
START_TIME = time.time()


@main_bp.route('/')
def home():
    """Renders the main chatbot interactive interface."""
    return render_template('index.html', app_name="RuleBot")


@main_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring service status."""
    uptime = round(time.time() - START_TIME, 2)
    return jsonify({
        "status": "healthy",
        "service": "RuleBot",
        "version": "2.0.0",
        "uptime_seconds": uptime,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


@main_bp.route('/api/info', methods=['GET'])
def api_info():
    """Provides system details, rule counts, and active capabilities."""
    rule_engine = current_app.extensions.get('rule_engine')
    gemini_service = current_app.extensions.get('gemini_service')

    rules_count = len(rule_engine.rules) if rule_engine else 0
    categories_count = len(rule_engine.categories) if rule_engine else 0
    gemini_active = gemini_service.is_available() if gemini_service else False

    return jsonify({
        "name": "RuleBot",
        "version": "2.0.0",
        "description": "Rule-Based + NLP Hybrid Chatbot Framework",
        "rules_count": rules_count,
        "categories_count": categories_count,
        "gemini_active": gemini_active,
        "features": [
            "Application Factory Pattern",
            "Pre-compiled Regex Engine",
            "NLP Intent & Entity Recognition",
            "Multi-turn Session Memory",
            "Web Speech API (Voice & TTS)",
            "Searchable Rule Explorer",
            "Dark & Light Themes"
        ]
    }), 200
