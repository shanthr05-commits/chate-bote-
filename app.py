
from flask import Flask, render_template, request, jsonify, session
from groq import Groq
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize Flask
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret")

# Initialize Groq
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Chat API
@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_message = data.get("message", "").strip()

        if not user_message:
            return jsonify({"reply": "Please enter a message."}), 400

        messages = session.get("messages", [])

        messages.append({
            "role": "user",
            "content": user_message
        })

        system_message = {
            "role": "system",
            "content": "You are a friendly and helpful AI assistant. Answer clearly and correctly."
        }

        chat_messages = [system_message] + messages

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=chat_messages,
            max_completion_tokens=1024
        )

        bot_reply = response.choices[0].message.content

        messages.append({
            "role": "assistant",
            "content": bot_reply
        })

        session["messages"] = messages[-20:]

        return jsonify({"reply": bot_reply})

    except Exception as e:
        print("ERROR DETAILS:", repr(e))

        return jsonify({
            "reply": "Sorry, something went wrong: " + str(e)
        }), 500


# Clear chat
@app.route("/clear", methods=["POST"])
def clear_chat():
    session.pop("messages", None)
    return jsonify({"message": "Chat cleared successfully"})


# Run application
if __name__ == "__main__":
    app.run(debug=True)
