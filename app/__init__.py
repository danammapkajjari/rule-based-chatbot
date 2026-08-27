"""
RuleBot Application Package
Flask Application Factory Pattern with modular services and Blueprints.
"""

from pathlib import Path
from flask import Flask, jsonify, request, render_template

from .config import get_config
from .utils.logger import setup_logger
from .services.rule_engine import RuleEngine
from .services.nlp_service import NLPService
from .services.memory_service import MemoryService
from .services.gemini_service import GeminiService


def create_app(config_class=None) -> Flask:
    """
    Creates and configures a Flask application instance.
    """
    # Locate project root templates and static folders
    base_dir = Path(__file__).resolve().parent.parent
    template_dir = base_dir / 'templates'
    static_dir = base_dir / 'static'

    app = Flask(
        __name__,
        template_folder=str(template_dir),
        static_folder=str(static_dir)
    )

    # 1. Load Configuration
    if config_class is None:
        config_class = get_config()
    app.config.from_object(config_class)

    # 2. Setup Central Logger
    logger = setup_logger("rulebot")
    logger.info("Initializing RuleBot Flask Application Factory...")

    # 3. Setup CORS
    try:
        from flask_cors import CORS
        CORS(app, resources={r"/*": {"origins": app.config.get('CORS_ORIGINS', '*')}})
        logger.info(f"CORS enabled with origins: {app.config.get('CORS_ORIGINS', '*')}")
    except ImportError:
        logger.warning("flask_cors not installed. Running without explicit CORS extension.")

    # 4. Initialize Core Services
    rule_engine = RuleEngine(
        rules_file=app.config.get('RULES_FILE'),
        fallbacks_file=app.config.get('FALLBACKS_FILE')
    )
    nlp_service = NLPService()
    memory_service = MemoryService()
    gemini_service = GeminiService(
        api_key=app.config.get('GEMINI_API_KEY'),
        model_name=app.config.get('GEMINI_MODEL', 'gemini-1.5-flash')
    )

    # Attach to app extensions
    app.extensions['rule_engine'] = rule_engine
    app.extensions['nlp_service'] = nlp_service
    app.extensions['memory_service'] = memory_service
    app.extensions['gemini_service'] = gemini_service

    # 5. Register Blueprints
    from .routes.main_routes import main_bp
    from .routes.chat_routes import chat_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(chat_bp)

    # 6. Error Handlers
    register_error_handlers(app)

    logger.info("RuleBot Application initialized and ready.")
    return app


def register_error_handlers(app: Flask) -> None:
    """Registers standard JSON and HTML error handlers."""

    @app.errorhandler(400)
    def bad_request_error(e):
        if request.path.startswith('/api/') or request.path == '/chat':
            return jsonify({"error": "Bad Request", "message": str(e)}), 400
        return jsonify({"error": "Bad Request"}), 400

    @app.errorhandler(404)
    def not_found_error(e):
        if request.path.startswith('/api/') or request.path == '/chat':
            return jsonify({"error": "Endpoint Not Found", "path": request.path}), 404
        return render_template('index.html', app_name="RuleBot"), 404

    @app.errorhandler(405)
    def method_not_allowed_error(e):
        return jsonify({"error": "Method Not Allowed", "method": request.method}), 405

    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred on the server."
        }), 500
