# ER:LC MDT — Mobile Data Terminal
### Step 1: Local Serverless App

---

## Project Structure

```
mdt/
├── main.py          ← Entry point
├── app.py           ← App shell + view routing
├── store.py         ← Data layer (JSON-backed, no server)
├── theme.py         ← ER:LC colour palette & fonts
├── widgets.py       ← Shared UI components
├── view_login.py    ← Login screen
├── view_events.py   ← Events dashboard (officers)
├── view_admin.py    ← Admin panel (create events, manage users)
├── requirements.txt
└── data/            ← Auto-created on first run
    ├── users.json   ← User accounts
    └── state.json   ← Events + active calls
```

---

## Quick Start

```bash
pip install customtkinter
python main.py
```

---

## Default Accounts (auto-seeded)

| Username  | Password   | Role        | Callsign     |
|-----------|------------|-------------|--------------|
| admin     | admin123   | admin       | ADMIN-01     |
| officer1  | pass123    | officer     | 1-ADAM-12    |
| officer2  | pass123    | officer     | 1-ADAM-14    |
| dispatch  | dispatch1  | dispatcher  | DISPATCH     |

> Accounts are stored in `data/users.json`. Add/remove via the Admin panel or edit the file directly.

---

## Features (Step 1)

- [x] Login with JSON-backed user auth
- [x] Role-based access (officer / dispatcher / admin)
- [x] Events view — see all active events with type, location, member count
- [x] Join / Leave a call (one call at a time enforced)
- [x] Admin panel — create, close, delete events
- [x] Admin panel — add / remove users
- [x] ER:LC dark blue/grey theme with Consolas font

---

## Step 2 Plan (upcoming)

Extract `store.py` into a standalone Flask/FastAPI server:

```
mdt/
├── client/          ← CustomTkinter frontend (talks to server)
│   ├── main.py
│   ├── api_client.py  ← replaces store.py calls
│   └── views/
└── server/          ← Python HTTP server
    ├── server.py
    ├── routes/
    └── data/
```

All `store.*` calls in views will be replaced with `api.*` calls over HTTP,
with the server owning the JSON files and broadcasting state changes.

---

## Call Logic

- A user can only be on **one call at a time**
- Joining a second call while on one is blocked (shows warning)
- Admin closing an event removes **all** members from that call
- State persists across app restarts via JSON files
