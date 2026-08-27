"""
RuleBot Main Entry Point & Legacy Interface
Provides backward-compatible Flask application instance and execution entry point.
"""

from app import create_app

# Instantiate the Flask application instance using the factory
app = create_app()

if __name__ == '__main__':
    host = app.config.get('HOST', '127.0.0.1')
    port = app.config.get('PORT', 5000)
    debug = app.config.get('DEBUG', True)
    
    print(f" * RuleBot running at: http://{host}:{port}/")
    app.run(host=host, port=port, debug=debug)
