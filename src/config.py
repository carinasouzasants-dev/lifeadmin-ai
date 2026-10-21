import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE)

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
RETRIEVAL_TOP_K = 4
MAX_SPREADSHEET_ROWS_IN_PROMPT = 40
PREVIEW_CHARACTER_LIMIT = 12_000
MAX_TASKS_PER_DOCUMENT = 30
GEMINI_MAX_RETRIES = 3
GEMINI_RETRY_BASE_SECONDS = 2
