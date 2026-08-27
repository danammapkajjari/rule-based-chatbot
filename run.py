"""
Application Entry Point
Runs the Flask development server using the Application Factory.
"""

from app import create_app

app = create_app()

if __name__ == '__main__':
    host = app.config.get('HOST', '127.0.0.1')
    port = app.config.get('PORT', 5000)
    debug = app.config.get('DEBUG', True)
    
    print(f" * Starting RuleBot Server on http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
