from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from brain import ask_jarvis, load_memory, conversation_history
import os

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)

conversation_history.extend(load_memory())

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/test")
def test():
    return "JARVIS IS ALIVE"

@app.route("/jarvis-data.js")
def jarvis_data():
    return send_from_directory("static", "jarvis-data.js")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_input = data.get("message", "")
    if not user_input:
        return jsonify({"reply": "No input received."})
    reply = ask_jarvis(user_input)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
