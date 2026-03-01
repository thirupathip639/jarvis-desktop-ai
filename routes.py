from flask import render_template, request, jsonify
from core.brain import JarvisBrain

_brain = None


def register_routes(app):
    global _brain

    @app.before_request
    def init_brain():
        global _brain
        if _brain is None:
            _brain = JarvisBrain(app.config["SCANNER"])

    @app.route("/")
    def index():
        s = app.config["SCANNER"].get_summary()
        return render_template("index.html", system=s)

    @app.route("/apps")
    def apps_page():
        s = app.config["SCANNER"].get_summary()
        return render_template("apps.html", system=s)

    @app.route("/files")
    def files_page():
        return render_template("files.html")

    @app.route("/api/command", methods=["POST"])
    def command():
        data = request.json or {}
        text = data.get("command", "").strip()
        if not text:
            return jsonify({"error": "No command provided"}), 400
        response = _brain.process(text)
        return jsonify(response)

    @app.route("/api/system")
    def system():
        return jsonify(app.config["SCANNER"].get_summary())

    @app.route("/api/resources")
    def resources():
        return jsonify(app.config["SCANNER"].get_resources())

    @app.route("/api/apps/all")
    def all_apps():
        search = request.args.get("q", "").lower().strip()
        apps = app.config["SCANNER"].get_all_apps()
        if search:
            apps = [a for a in apps if search in a["name"].lower()]
        return jsonify({"apps": apps, "total": len(apps)})

    @app.route("/api/open", methods=["POST"])
    def open_item():
        data   = request.json or {}
        target = data.get("target", "")
        result = app.config["SCANNER"].open_app(target)
        return jsonify({"text": result})

    @app.route("/api/open-url", methods=["POST"])
    def open_url():
        data   = request.json or {}
        url    = data.get("url", "")
        result = app.config["SCANNER"].open_url(url)
        return jsonify({"text": result})

    @app.route("/api/delete", methods=["POST"])
    def delete_file():
        data      = request.json or {}
        path      = data.get("path", "")
        permanent = data.get("permanent", False)
        if not path:
            return jsonify({"success": False, "error": "No file path provided"}), 400
        result = app.config["SCANNER"].delete_file(path, use_trash=not permanent)
        return jsonify(result)

    @app.route("/api/files")
    def list_files():
        folder = request.args.get("folder", "")
        result = app.config["SCANNER"].list_files(folder or None)
        return jsonify(result)

    @app.route("/api/reminders")
    def list_reminders():
        return jsonify(app.config["SCANNER"].list_reminders())

    @app.route("/api/reminders/pending")
    def pending_reminders():
        return jsonify(app.config["SCANNER"].get_pending_reminders())

    @app.route("/api/reminders/add", methods=["POST"])
    def add_reminder():
        data    = request.json or {}
        message = data.get("message", "")
        minutes = data.get("minutes", 5)
        if not message:
            return jsonify({"success": False, "error": "No message"}), 400
        result = app.config["SCANNER"].add_reminder(message, int(minutes))
        return jsonify(result)

    @app.route("/api/whatsapp", methods=["POST"])
    def send_whatsapp():
        data      = request.json or {}
        recipient = data.get("to", "")
        message   = data.get("message", "")
        if not recipient or not message:
            return jsonify({"success": False, "error": "Missing to or message"}), 400
        result = _brain._send_whatsapp(recipient, message)
        return jsonify(result)

    @app.route("/api/email", methods=["POST"])
    def send_email():
        data      = request.json or {}
        recipient = data.get("to", "")
        subject   = data.get("subject", "Message from JARVIS")
        body      = data.get("body", "")
        if not recipient or not body:
            return jsonify({"success": False, "error": "Missing to or body"}), 400
        result = _brain._send_email(recipient, subject, body)
        return jsonify(result)

    @app.route("/api/history")
    def history():
        global _brain
        if _brain:
            return jsonify(_brain.conversation_history[-30:])
        return jsonify([])

    @app.route("/api/rescan")
    def rescan():
        scanner = app.config["SCANNER"]
        apps    = scanner.scan()
        return jsonify({"status": "ok", "apps_found": len(apps)})

    @app.route("/api/vision/analyze", methods=["POST"])
    def vision_analyze():
        from core.vision import VisionModule
        data   = request.json or {}
        mode   = data.get("mode", "general")
        vision = VisionModule()
        if mode == "errors":
            result = vision.analyze_for_errors()
        elif mode == "window":
            result = vision.describe_active_window()
        else:
            result = vision.analyze_screen()
        return jsonify(result)

    @app.route("/api/rag/index", methods=["POST"])
    def rag_index():
        from core.rag import RAGModule
        rag = RAGModule()
        result = rag.index_documents()
        return jsonify({"status": "ok", "message": result})

    @app.route("/api/rag/query", methods=["POST"])
    def rag_query():
        from core.rag import RAGModule
        data = request.json or {}
        question = data.get("question", "")
        if not question:
            return jsonify({"status": "error", "message": "No question provided"}), 400
        rag = RAGModule()
        result = rag.query(question)
        return jsonify({"status": "ok", "result": result})