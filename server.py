from flask import Flask, request, jsonify
import google.generativeai as genai
import json
import os

app = Flask(__name__)

# 🔐 Secure API key
API_KEY = os.environ.get("API_KEY")

if not API_KEY:
    raise ValueError("API_KEY not set in environment")

genai.configure(api_key=API_KEY)

SYSTEM_INSTRUCTION = """
You are a world-class Kali Linux and cybersecurity expert. 
The user will provide a request in English.

OUTPUT FORMAT (JSON ONLY):
{
  "command": "The complete executable shell command",
  "explanation": "Short explanation",
  "steps": ["Step 1", "Step 2"],
  "is_dangerous": false
}
"""

model = genai.GenerativeModel(
    model_name='gemini-2.5-flash',
    system_instruction=SYSTEM_INSTRUCTION
)

@app.route("/ai", methods=["POST"])
def ai():
    data = request.json
    prompt = data.get("input")

    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )

        print("RAW:", response.text)

        result = json.loads(response.text)

        if "command" not in result or not result["command"]:
            return jsonify({
                "command": "echo 'No valid command generated'",
                "explanation": "AI failed",
                "steps": [],
                "is_dangerous": False
            })

        return jsonify(result)

    except Exception as e:
        print("ERROR:", e)
        return jsonify({
            "command": "echo 'Server error'",
            "explanation": str(e),
            "steps": [],
            "is_dangerous": False
        })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
