"""
ER:LC MDT — Coquille de l'application
Gère le routage des vues : connexion → principal (événements + onglet Admin optionnel)
"""

import customtkinter as ctk
from theme import *
from widgets import TopBar, MDTButton, Divider


class MDTApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("MilSim [MDT] — Terminal de Données Mobiles")
        self.geometry("1100x700")
        self.minsize(900, 580)
        self.configure(fg_color=BG_ROOT)

        self._current_user: dict | None = None
        self._active_view  = None

        self._show_login()

    # ── View routing ──────────────────────────────────────────────────────────

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    def _show_login(self):
        self._clear()
        from view_login import LoginView
        LoginView(self, on_login_success=self._on_login).pack(fill="both", expand=True)

    def _on_login(self, user: dict):
        self._current_user = user
        self._show_main()

    def _show_main(self):
        self._clear()
        user = self._current_user

        # ── Top bar ───────────────────────────────────────────────────────────
        top = TopBar(self, user=user, on_logout=self._logout)
        top.pack(fill="x", side="top")

        # ── Sidebar nav ───────────────────────────────────────────────────────
        sidebar = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=0, width=160)
        sidebar.pack(fill="y", side="left")
        sidebar.pack_propagate(False)

        Divider(sidebar).pack(fill="x")

        nav_items = [("ÉVÉNEMENTS",  "events")]
        if user.get("role") in ("admin", "dispatcher"):
            nav_items.append(("ADMIN",  "admin"))

        self._nav_buttons: dict[str, ctk.CTkButton] = {}

        for label, key in nav_items:
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                font=FONT_HEADING,
                height=44,
                fg_color="transparent",
                hover_color=BG_CARD,
                text_color=TEXT_SECONDARY,
                anchor="w",
                corner_radius=0,
                command=lambda k=key: self._switch_view(k),
            )
            btn.pack(fill="x", padx=0)
            self._nav_buttons[key] = btn

        # Version en bas
        ctk.CTkLabel(
            sidebar, text="v1.0  ÉTAPE 1\nMODE LOCAL",
            font=FONT_SMALL, text_color=TEXT_MUTED,
        ).pack(side="bottom", pady=12)

        # Séparateur droit
        Divider(sidebar).pack(side="right", fill="y")

        # ── Content area ──────────────────────────────────────────────────────
        self._content_area = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self._content_area.pack(fill="both", expand=True, side="right")

        # Default view
        self._switch_view("events")

    def _switch_view(self, key: str):
        # Clear content
        for w in self._content_area.winfo_children():
            w.destroy()

        # Update nav button styles
        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(fg_color=BG_CARD, text_color=TEXT_PRIMARY)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_SECONDARY)

        self._active_view = key

        if key == "events":
            from view_events import EventsView
            EventsView(self._content_area, user=self._current_user).pack(fill="both", expand=True)

        elif key == "admin":
            from view_admin import AdminView
            AdminView(self._content_area, user=self._current_user).pack(fill="both", expand=True)

    def _logout(self):
        self._current_user = None
        self._show_login()
