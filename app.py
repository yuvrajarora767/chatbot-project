import os

from flask import Flask, jsonify, render_template, request

from chatbot import ChatService

app = Flask(__name__)
chat_service = ChatService()


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify(chat_service.health())


@app.post("/api/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()

    if not message:
        return jsonify({"error": "Please enter a message."}), 400
    if len(message) > 500:
        return jsonify({"error": "Please keep messages under 500 characters."}), 400

    return jsonify(chat_service.respond(message))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=True)
