import logging
import os
import time

from google import genai

from src.config import (
    ENV_FILE,
    GEMINI_MAX_RETRIES,
    GEMINI_RETRY_BASE_SECONDS,
    MODEL_NAME,
)

logger = logging.getLogger("lifeadmin.ai")

TEMPORARY_ERROR_MARKERS = (
    "503",
    "UNAVAILABLE",
    "429",
    "RESOURCE_EXHAUSTED",
)


def get_gemini_client() -> genai.Client:
    """Create a Gemini client using the key from the environment."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            f"GEMINI_API_KEY was not found in {ENV_FILE}."
        )

    return genai.Client(api_key=api_key)


def generate_response(prompt: str) -> str:
    """Generate a text response using Gemini.

    Temporary overload errors are retried with exponential backoff.
    Configuration errors are raised immediately.
    """

    client = get_gemini_client()
    last_error: Exception | None = None

    for attempt in range(GEMINI_MAX_RETRIES):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            text = response.text

            if not text:
                raise RuntimeError("Gemini returned an empty response.")

            return text

        except Exception as error:
            if not is_temporary_error(error):
                raise

            last_error = error
            logger.warning(
                "Temporary Gemini error on attempt %s (%s).",
                attempt + 1,
                type(error).__name__,
            )

            if attempt == GEMINI_MAX_RETRIES - 1:
                break

            time.sleep(GEMINI_RETRY_BASE_SECONDS * (2 ** attempt))

    raise RuntimeError(
        "Gemini is temporarily unavailable after "
        f"{GEMINI_MAX_RETRIES} attempts. Please try again."
    ) from last_error


def is_temporary_error(error: Exception) -> bool:
    """Return whether the failure is worth retrying."""

    message = str(error)
    return any(marker in message for marker in TEMPORARY_ERROR_MARKERS)
