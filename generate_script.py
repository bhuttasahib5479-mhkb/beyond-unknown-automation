
import os
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY secret is missing")

MODEL = "gemini-3.8-flash"
URL = (
    f"https://generativelanguage.googleapis.com/v1beta/"
    f"models/{MODEL}:generateContent"
)

prompt = """
You are the professional scriptwriter for a YouTube
channel called Beyond The Unknown.

Create one original, engaging English YouTube video
script for an American audience.

Choose a fascinating topic from:
Mystery, Survival, Unsolved Stories, or Strange History.

Requirements:
- Create a powerful opening hook.
- Write an engaging 8-10 minute narration.
- Use natural American English.
- Divide the script into clear sections.
- Keep viewers curious throughout.
- End with a strong conclusion and subscribe call.
- Include a YouTube title, description and hashtags.
- Do not invent facts, quotes, dates or evidence.
- Clearly distinguish documented facts from theories.
- Avoid copying existing scripts.

Format:
TITLE:
DESCRIPTION:
HASHTAGS:
FULL SCRIPT:
"""

payload = {
    "contents": [{
        "parts": [{"text": prompt}]
    }],
    "generationConfig": {
        "temperature": 0.8,
        "maxOutputTokens": 6500
    }
}

request = urllib.request.Request(
    URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY
    },
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    text = result["candidates"][0]["content"]["parts"][0]["text"]

    folder = Path("output")
    folder.mkdir(exist_ok=True)

    filename = datetime.now(timezone.utc).strftime(
        "script_%Y%m%d_%H%M%S.md"
    )

    (folder / filename).write_text(text, encoding="utf-8")

    print("SUCCESS: AI script generated!")
    print("Saved:", folder / filename)

except urllib.error.HTTPError as error:
    print("Gemini API Error:", error.code)
    print(error.read().decode("utf-8"))
    raise

except Exception as error:
    print("Automation Error:", str(error))
    raise
  
