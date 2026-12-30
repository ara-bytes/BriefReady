import os
import json
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/style.css")
def css():
    return send_from_directory(".", "style.css")


@app.route("/script.js")
def js():
    return send_from_directory(".", "script.js")


# Fallback analysis when Gemini is unavailable
def fallback_analysis(project_text):

    items = [
        line.strip(" -•\t")
        for line in project_text.splitlines()
        if line.strip()
    ]

    title = items[0][:70] if items else "Untitled Project"

    return {
        "confirmed": items,
        "unclear": [
            "Some project details may need further clarification."
        ],
        "missing": [
            "Target users are not clearly specified.",
            "Technology stack is not specified.",
            "Project timeline is not specified."
        ],
        "questions": [
            "Who are the main users of this project?",
            "Which technologies will be used?",
            "What is the expected project timeline?"
        ],
        "project_brief": {
            "title": title,
            "overview": project_text,
            "objectives": [
                "Develop a solution based on the provided requirements."
            ],
            "deliverables": [
                "Project implementation",
                "Working project demonstration"
            ]
        },
        "mode": "fallback"
    }


@app.route("/analyse", methods=["POST"])
def analyse():

    data = request.get_json(silent=True) or {}
    project_text = data.get("text", "").strip()

    if not project_text:
        return jsonify({
            "error": "Please enter project requirements."
        }), 400

    prompt = f"""
You are BriefReady, an AI project requirements analyst.

Analyse the user's project description carefully.

RULES:
1. Confirmed: Only requirements explicitly stated by the user.
2. Unclear: Requirements needing more explanation.
3. Missing: Important information not provided.
4. Never invent requirements or assume user decisions.
5. Generate useful clarification questions.
6. Keep language simple and clear.
7. Separate confirmed facts from suggestions.

Return ONLY valid JSON:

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

        if not client:
            raise ValueError("Gemini API key is unavailable.")

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={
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

        result["mode"] = "ai"

        return jsonify(result), 200

    except Exception as error:

        print("AI Error:", error)
        print("Using fallback analysis.")

        result = fallback_analysis(project_text)

        return jsonify(result), 200


if __name__ == "__main__":
    app.run(debug=True)
