import json
from pathlib import Path
from typing import List, Dict, Any

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
STORE_FILE = DATA_DIR / "emails.json"


def save_emails(emails: List[Dict[str, Any]]) -> None:
    try:
        with STORE_FILE.open('w', encoding='utf-8') as f:
            json.dump(emails, f, ensure_ascii=False, indent=2)
    except Exception:
        # best-effort; don't crash the server on disk write failures
        pass


def load_emails() -> List[Dict[str, Any]]:
    if not STORE_FILE.exists():
        return []
    try:
        with STORE_FILE.open('r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []
