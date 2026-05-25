from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv
import redis
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

# OpenAI Client
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# Redis Connection
r = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=os.getenv("REDIS_PORT"),
    decode_responses=True
)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():

    user_message = request.json.get("message")

    # Store user message in Redis
    r.set("last_message", user_message)

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=user_message
        )

        bot_reply = response.output_text

        # Store AI response in Redis
        r.set("last_reply", bot_reply)

        return jsonify({
            "reply": bot_reply
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
