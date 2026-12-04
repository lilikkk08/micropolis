import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
DATABASE = ROOT / os.getenv("DEMO_DATABASE", "registry.sqlite3")
PORT = int(os.getenv("DEMO_PORT", "8000"))
