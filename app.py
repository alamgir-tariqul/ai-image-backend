# app.py
import os
import re
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI

# Load .env only for local testing
load_dotenv()

# Read API Key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("❌ OPENAI_API_KEY not found. Add it in Render Environment Variables.")

# Initialize OpenAI Client
client = OpenAI(api_key=OPENAI_API_KEY)

# Flask App
app = Flask(__name__)

# Allow frontend (WordPress) to call this API
CORS(app, resources={r"/*": {"origins": "*"}})


# --- Living Object Filter (Same as your main.py logic) ---
def contains_living_things(prompt: str) -> bool:
    keywords = [
        "human", "man", "woman", "boy", "girl", "person",
        "animal", "dog", "cat", "bird", "fish", "insect"
    ]
    pattern = re.compile(r'\b(' + '|'.join(keywords) + r')\b', re.IGNORECASE)
    return bool(pattern.search(prompt))


# --- Health Check Endpoint ---
@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "ok", "message": "Backend is running"}), 200


# --- Main Image Generation API ---
@app.route("/generate-image", methods=["POST"])
def generate_image():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    prompt = (data.get("prompt") or "").strip()

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    if contains_living_things(prompt):
        return jsonify({"error": "❌ Image generation not allowed for humans or animals."}), 403

    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024"
        )

        image_url = response.data[0].url
        return jsonify({"image_url": image_url}), 200

    except Exception as e:
        return jsonify({"error": f"❌ Error: {str(e)}"}), 500


# --- Run App (Render sets the PORT) ---
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
