from pathlib import Path
import os
import time

from dotenv import load_dotenv
from google import genai


# =========================================================
# Environment
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE)


# =========================================================
# Gemini configuration
# =========================================================

MODEL_NAME = "gemini-3.5-flash-lite"


# =========================================================
# Gemini client
# =========================================================

def get_gemini_client() -> genai.Client:
    """
    Create and return a Gemini API client.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            f"GEMINI_API_KEY was not found in {ENV_FILE}."
        )

    return genai.Client(api_key=api_key)


# =========================================================
# Response generation
# =========================================================

def generate_response(
    prompt: str,
) -> str:
    """
    Generate a text response using Gemini.

    Temporary API errors such as 503 are retried
    automatically with exponential backoff.
    """

    client = get_gemini_client()

    max_retries = 3
    base_delay = 2

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )

            if not response.text:
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            return response.text

        except Exception as error:
            error_message = str(error)

            is_temporary_error = (
                "503" in error_message
                or "UNAVAILABLE" in error_message
                or "429" in error_message
                or "RESOURCE_EXHAUSTED" in error_message
            )

            if not is_temporary_error:
                raise

            if attempt == max_retries - 1:
                raise RuntimeError(
                    "Gemini is temporarily unavailable after "
                    f"{max_retries} attempts. Please try again."
                ) from error

            delay = base_delay * (2 ** attempt)

            time.sleep(delay)