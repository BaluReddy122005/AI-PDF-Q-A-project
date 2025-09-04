import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is not set. Put it in .env")

STORAGE_ROOT = Path(os.getenv("STORAGE_ROOT", "./data/uploads"))
INDEX_ROOT = Path(os.getenv("INDEX_ROOT", "./data/index"))
STORAGE_ROOT.mkdir(parents=True, exist_ok=True)
INDEX_ROOT.mkdir(parents=True, exist_ok=True)

# GenAI client (Gemini API via API key)
client = genai.Client(api_key=GEMINI_API_KEY)

# model names
GENERATION_MODEL = os.getenv("GENERATION_MODEL", "gemini-2.5-flash")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")