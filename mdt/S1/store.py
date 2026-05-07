"""
ER:LC MDT — Base de données locale (JSON, sans serveur)
Gère : utilisateurs, sessions, événements, participation aux appels
"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
DATA_DIR   = Path(__file__).resolve().parent / "data"
USERS_FILE = DATA_DIR / "users.json"
STATE_FILE = DATA_DIR / "state.json"   # événements + appels actifs


def _ensure_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # ── Générer les utilisateurs si manquants ─────────────────────────────────
    if not USERS_FILE.exists():
        seed_users = [
            {"id": "u1", "username": "admin",   "password": "admin123",  "role": "admin",     "callsign": "ADMIN-01"},
            {"id": "u2", "username": "officer1","password": "pass123",   "role": "officer",   "callsign": "1-ADAM-12"},
            {"id": "u3", "username": "officer2","password": "pass123",   "role": "officer",   "callsign": "1-ADAM-14"},
            {"id": "u4", "username": "dispatch","password": "dispatch1", "role": "dispatcher","callsign": "DISPATCH"},
        ]
        USERS_FILE.write_text(json.dumps(seed_users, indent=2))

    # ── Générer l'état si manquant ───────────────────────────────────────────
    if not STATE_FILE.exists():
        seed_state = {"events": [], "active_calls": {}}
        STATE_FILE.write_text(json.dumps(seed_state, indent=2))


def _load_users() -> list:
    _ensure_data()
    return json.loads(USERS_FILE.read_text())


def _load_state() -> dict:
    _ensure_data()
    return json.loads(STATE_FILE.read_text())


def _save_state(state: dict):
    STATE_FILE.write_text(json.dumps(state, indent=2))


# ── Initialiser les données à l'importation ───────────────────────────────────
_ensure_data()


# ══════════════════════════════════════════════════════════════════════════════
# AUTHENTIFICATION
# ══════════════════════════════════════════════════════════════════════════════

def login(username: str, password: str) -> dict | None:
    """Return user dict on success, None on failure."""
    for user in _load_users():
        if user["username"].lower() == username.lower() and user["password"] == password:
            return user
    return None


def get_all_users() -> list:
    return _load_users()


def add_user(username: str, password: str, role: str, callsign: str) -> dict:
    users = _load_users()
    for u in users:
        if u["username"].lower() == username.lower():
            raise ValueError(f"Le nom d'utilisateur '{username}' existe déjà.")
    new_user = {
        "id": f"u{uuid.uuid4().hex[:6]}",
        "username": username,
        "password": password,
        "role": role,
        "callsign": callsign,
    }
    users.append(new_user)
    USERS_FILE.write_text(json.dumps(users, indent=2))
    return new_user


def delete_user(user_id: str):
    users = [u for u in _load_users() if u["id"] != user_id]
    USERS_FILE.write_text(json.dumps(users, indent=2))


# ══════════════════════════════════════════════════════════════════════════════
# ÉVÉNEMENTS
# ══════════════════════════════════════════════════════════════════════════════

def get_events() -> list:
    return _load_state()["events"]


def create_event(title: str, event_type: str, location: str, description: str, created_by: str) -> dict:
    state = _load_state()
    event = {
        "id":          f"e{uuid.uuid4().hex[:8]}",
        "title":       title,
        "type":        event_type,      # e.g. "Traffic Stop", "Pursuit", "Medical", "Fire"
        "location":    location,
        "description": description,
        "created_by":  created_by,
        "created_at":  datetime.now().strftime("%H:%M:%S"),
        "status":      "active",        # active | closed
        "members":     [],              # list of user_ids currently on this call
    }
    state["events"].insert(0, event)
    _save_state(state)
    return event


def update_event(event_id: str, **kwargs):
    state = _load_state()
    for ev in state["events"]:
        if ev["id"] == event_id:
            ev.update(kwargs)
            break
    _save_state(state)


def close_event(event_id: str):
    state = _load_state()
    # Remove all members from this call
    for ev in state["events"]:
        if ev["id"] == event_id:
            for uid in ev["members"]:
                state["active_calls"].pop(uid, None)
            ev["members"] = []
            ev["status"]  = "closed"
            break
    _save_state(state)


def delete_event(event_id: str):
    state = _load_state()
    state["events"] = [e for e in state["events"] if e["id"] != event_id]
    _save_state(state)


# ══════════════════════════════════════════════════════════════════════════════
# APPELS  (rejoindre / quitter)
# ══════════════════════════════════════════════════════════════════════════════

def get_user_current_call(user_id: str) -> str | None:
    """Return event_id if the user is on a call, else None."""
    return _load_state()["active_calls"].get(user_id)


def join_call(user_id: str, event_id: str) -> bool:
    """
    Join a call. Returns False if user is already on a different call.
    Leaves the previous call automatically if it's the same event (idempotent).
    """
    state = _load_state()
    current = state["active_calls"].get(user_id)

    if current == event_id:
        return True  # already in this call

    if current is not None:
        return False  # user is busy on another call — deny

    # Ajouter un utilisateur à l'événement
    for ev in state["events"]:
        if ev["id"] == event_id and ev["status"] == "active":
            if user_id not in ev["members"]:
                ev["members"].append(user_id)
            state["active_calls"][user_id] = event_id
            _save_state(state)
            return True

    return False  # event not found / closed


def leave_call(user_id: str, event_id: str):
    state = _load_state()
    for ev in state["events"]:
        if ev["id"] == event_id:
            ev["members"] = [m for m in ev["members"] if m != user_id]
            break
    state["active_calls"].pop(user_id, None)
    _save_state(state)
