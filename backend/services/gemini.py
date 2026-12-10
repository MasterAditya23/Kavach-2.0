import os
from dotenv import load_dotenv
from google import genai

# Read GEMINI_API_KEY from backend/.env
load_dotenv()

MODEL_NAME = "gemini-3.5-flash"

_api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=_api_key) if _api_key else None


def ask_gemini(prompt: str) -> str:
    """Send a prompt to Gemini and return its JSON text reply."""
    if client is None:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to backend/.env")

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    return response.text