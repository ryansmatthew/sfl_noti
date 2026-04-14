import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
STATE_FILE = BASE_DIR / ".state.json"


def load_state():
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def load_runtime_state():
    state = load_state()
    state.setdefault("sent_event_ids", {})
    state.setdefault("last_run_at", 0)
    state.setdefault("snapshots", {})
    return state
