
import os
import json
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY missing. Check your .env file.")

client = genai.Client(api_key=api_key)


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/style.css")
def css():
    return send_from_directory(".", "style.css")


@app.route("/script.js")
def js():
    return send_from_directory(".", "script.js")


@app.route("/analyse", methods=["POST"])
def analyse():
    data = request.get_json(silent=True) or {}
    project_text = data.get("text", "").strip()

    if not project_text:
        return jsonify({"error": "Please enter project requirements."}), 400

    prompt = f"""
You are BriefReady, an AI project requirements analyst.

Analyse the user's project description carefully.

RULES:
1. Confirmed: Only requirements explicitly stated by the user.
2. Unclear: Requirements mentioned but needing more explanation.
3. Missing: Important information not provided.
4. Never invent requirements or assume user decisions.
5. Generate useful clarification questions.
6. Keep the language simple and clear.
7. Project brief must distinguish confirmed facts from suggestions.

Return ONLY valid JSON in this exact format:

{{
    "confirmed": ["requirement 1"],
    "unclear": ["unclear detail 1"],
    "missing": ["missing detail 1"],
    "questions": ["question 1"],
    "project_brief": {{
        "title": "Project title",
        "overview": "Short project overview",
        "objectives": ["objective 1"],
        "deliverables": ["deliverable 1"]
    }}
}}

Project description:
{project_text}
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=
            {
                "response_mime_type": "application/json"
            }
        )

        result = json.loads(response.text)

        required_fields = [
            "confirmed",
            "unclear",
            "missing",
            "questions",
            "project_brief"
        ]

        for field in required_fields:
            if field not in result:
                raise ValueError(f"Missing field: {field}")

        return jsonify(result)

    except Exception as error:
        print("AI Error:", error)
        return jsonify({
            "error": "AI analysis failed. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
