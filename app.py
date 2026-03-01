from flask import Flask
from core.system_scanner import SystemScanner

_scanner: SystemScanner = None

def create_app(scanner: SystemScanner = None):
    global _scanner
    if scanner:
        _scanner = scanner
    else:
        _scanner = SystemScanner()
        _scanner.scan()

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = "jarvis_secret_2024"

    # Attach scanner to app context
    app.config["SCANNER"] = _scanner

    # Register routes
    from routes import register_routes
    register_routes(app)

    return app
