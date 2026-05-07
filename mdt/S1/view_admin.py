"""
ER:LC MDT — Vue Admin
Gérer les événements et les utilisateurs
"""

import customtkinter as ctk
from theme import *
from widgets import MDTButton, CardFrame, ScrollableCardList, EventTypeBadge, InputField, Divider
import store

EVENT_TYPES = ["Contrôle routier", "Poursuite", "Médical", "Incendie", "Code 4", "Perturbation", "Autre"]
USER_ROLES  = ["officer", "dispatcher", "admin"]
ROLE_LABELS = {
    "officer": "Agent",
    "dispatcher": "Répartiteur",
    "admin": "Administrateur",
}


class AdminView(ctk.CTkFrame):

    def __init__(self, master, user: dict, **kwargs):
        super().__init__(master, fg_color=BG_ROOT, corner_radius=0, **kwargs)
        self.user = user
        self._active_tab = "events"
        self._build()
        self.refresh()

    def _build(self):
        # ── Barre d'onglets ───────────────────────────────────────────────────
        tab_bar = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=0, height=42)
        tab_bar.pack(fill="x", side="top")
        tab_bar.pack_propagate(False)

        self.tab_events_btn = ctk.CTkButton(
            tab_bar, text="ÉVÉNEMENTS", font=FONT_HEADING, width=120, height=42,
            fg_color=BG_CARD, hover_color=BG_CARD, text_color=TEXT_PRIMARY,
            corner_radius=0, command=lambda: self._switch_tab("events"),
        )
        self.tab_events_btn.pack(side="left")

        self.tab_users_btn = ctk.CTkButton(
            tab_bar, text="UTILISATEURS", font=FONT_HEADING, width=120, height=42,
            fg_color="transparent", hover_color=BG_CARD, text_color=TEXT_SECONDARY,
            corner_radius=0, command=lambda: self._switch_tab("users"),
        )
        self.tab_users_btn.pack(side="left")

        Divider(self).pack(fill="x")

        # ── Sélecteur de contenu ───────────────────────────────────────────────
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True)

        self._build_events_panel()
        self._build_users_panel()
        # Show default tab
        self.events_panel.pack(fill="both", expand=True)

    # ── Panneau des événements ───────────────────────────────────────────────

    def _build_events_panel(self):
        self.events_panel = ctk.CTkFrame(self.content, fg_color="transparent")

        # Séparer gauche (liste) / droite (formulaire) horizontalement
        left = ctk.CTkFrame(self.events_panel, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=(12, 6), pady=10)

        ctk.CTkLabel(left, text="ÉVÉNEMENTS ACTIFS", font=FONT_HEADING,
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 6))

        self.event_list = ScrollableCardList(left)
        self.event_list.pack(fill="both", expand=True)

        self.empty_events_label = ctk.CTkLabel(
            self.event_list, text="Aucun événement actif.",
            font=FONT_BODY, text_color=TEXT_MUTED,
        )

        # Droite — formulaire de création
        right = CardFrame(self.events_panel)
        right.pack(side="right", fill="y", padx=(6, 12), pady=10, ipadx=0)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(form, text="CRÉER UN ÉVÉNEMENT", font=FONT_HEADING,
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 8))
        Divider(form).pack(fill="x", pady=(0, 12))

        def lbl(t): ctk.CTkLabel(form, text=t, font=FONT_SMALL, text_color=TEXT_MUTED,
                                  anchor="w").pack(fill="x")

        lbl("TITRE DE L'ÉVÉNEMENT")
        self.f_title = InputField(form, placeholder="ex. Contrôle routier sur Main St", width=240)
        self.f_title.pack(fill="x", pady=(2, 8))

        lbl("EMPLACEMENT")
        self.f_location = InputField(form, placeholder="ex. Main St & Oak Ave", width=240)
        self.f_location.pack(fill="x", pady=(2, 8))

        lbl("DESCRIPTION")
        self.f_desc = InputField(form, placeholder="Détails brefs…", width=240)
        self.f_desc.pack(fill="x", pady=(2, 8))

        lbl("TYPE D'ÉVÉNEMENT")
        self.f_type = ctk.CTkComboBox(
            form, values=EVENT_TYPES, width=240, font=FONT_BODY,
            fg_color=BG_INPUT, border_color=BORDER, text_color=TEXT_PRIMARY,
            button_color=ACCENT_DIM, button_hover_color=ACCENT_BLUE,
            dropdown_fg_color=BG_PANEL, dropdown_text_color=TEXT_PRIMARY,
            corner_radius=3, height=34,
        )
        self.f_type.set(EVENT_TYPES[0])
        self.f_type.pack(fill="x", pady=(2, 12))

        self.create_event_error = ctk.CTkLabel(form, text="", font=FONT_SMALL,
                                                text_color=STATUS_DANGER, anchor="w")
        self.create_event_error.pack(fill="x")

        MDTButton(form, text="▶  CRÉER L'ÉVÉNEMENT", variant="primary",
                  height=36, width=240, command=self._create_event).pack(fill="x")

    # ── Panneau des utilisateurs ──────────────────────────────────────────────

    def _build_users_panel(self):
        self.users_panel = ctk.CTkFrame(self.content, fg_color="transparent")

        left = ctk.CTkFrame(self.users_panel, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=(12, 6), pady=10)

        ctk.CTkLabel(left, text="UTILISATEURS ENREGISTRÉS", font=FONT_HEADING,
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 6))

        self.user_list = ScrollableCardList(left)
        self.user_list.pack(fill="both", expand=True)

        # Droite — formulaire d'ajout d'utilisateur
        right = CardFrame(self.users_panel)
        right.pack(side="right", fill="y", padx=(6, 12), pady=10)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(form, text="AJOUTER UN UTILISATEUR", font=FONT_HEADING,
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 8))
        Divider(form).pack(fill="x", pady=(0, 12))

        def lbl(t): ctk.CTkLabel(form, text=t, font=FONT_SMALL, text_color=TEXT_MUTED,
                                  anchor="w").pack(fill="x")

        lbl("NOM D'UTILISATEUR")
        self.u_username = InputField(form, placeholder="Nom d'utilisateur", width=240)
        self.u_username.pack(fill="x", pady=(2, 8))

        lbl("MOT DE PASSE")
        self.u_password = InputField(form, placeholder="Mot de passe", show="●", width=240)
        self.u_password.pack(fill="x", pady=(2, 8))

        lbl("INDICATIF")
        self.u_callsign = InputField(form, placeholder="ex. 1-ADAM-12", width=240)
        self.u_callsign.pack(fill="x", pady=(2, 8))

        lbl("RÔLE")
        self.u_role = ctk.CTkComboBox(
            form, values=[ROLE_LABELS[r] for r in USER_ROLES], width=240, font=FONT_BODY,
            fg_color=BG_INPUT, border_color=BORDER, text_color=TEXT_PRIMARY,
            button_color=ACCENT_DIM, button_hover_color=ACCENT_BLUE,
            dropdown_fg_color=BG_PANEL, dropdown_text_color=TEXT_PRIMARY,
            corner_radius=3, height=34,
        )
        self.u_role.set(ROLE_LABELS["officer"])
        self.u_role.pack(fill="x", pady=(2, 12))

        self.add_user_error = ctk.CTkLabel(form, text="", font=FONT_SMALL,
                                            text_color=STATUS_DANGER, anchor="w")
        self.add_user_error.pack(fill="x")

        MDTButton(form, text="▶  AJOUTER", variant="primary",
                  height=36, width=240, command=self._add_user).pack(fill="x")

    # ── Tab switching ─────────────────────────────────────────────────────────

    def _switch_tab(self, tab: str):
        self._active_tab = tab
        self.events_panel.pack_forget()
        self.users_panel.pack_forget()

        if tab == "events":
            self.events_panel.pack(fill="both", expand=True)
            self.tab_events_btn.configure(fg_color=BG_CARD, text_color=TEXT_PRIMARY)
            self.tab_users_btn.configure(fg_color="transparent", text_color=TEXT_SECONDARY)
        else:
            self.users_panel.pack(fill="both", expand=True)
            self.tab_users_btn.configure(fg_color=BG_CARD, text_color=TEXT_PRIMARY)
            self.tab_events_btn.configure(fg_color="transparent", text_color=TEXT_SECONDARY)

        self.refresh()

    # ── Refresh ───────────────────────────────────────────────────────────────

    def refresh(self):
        if self._active_tab == "events":
            self._refresh_events()
        else:
            self._refresh_users()

    def _refresh_events(self):
        for w in self.event_list.winfo_children():
            if w is not self.empty_events_label:
                w.destroy()
        events = [e for e in store.get_events() if e["status"] == "active"]
        if not events:
            self.empty_events_label.pack(pady=40)
            return
        self.empty_events_label.pack_forget()
        for ev in events:
            self._build_admin_event_card(ev)

    def _build_admin_event_card(self, event: dict):
        card = CardFrame(self.event_list)
        card.pack(fill="x", pady=4, padx=2)

        stripe_color = EventTypeBadge.TYPE_COLORS.get(event["type"], "#374151")
        ctk.CTkFrame(card, width=5, fg_color=stripe_color,
                     corner_radius=0).pack(side="left", fill="y")

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(side="left", fill="both", expand=True, padx=10, pady=8)

        row1 = ctk.CTkFrame(body, fg_color="transparent")
        row1.pack(fill="x")
        ctk.CTkLabel(row1, text=event["title"], font=FONT_HEADING,
                     text_color=TEXT_PRIMARY).pack(side="left")
        EventTypeBadge(row1, event["type"]).pack(side="left", padx=6)
        ctk.CTkLabel(row1, text=f"👥 {len(event.get('members', []))}",
                     font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(side="right")

        ctk.CTkLabel(body, text=f"📍 {event['location']}  ·  {event['created_at']}",
                     font=FONT_SMALL, text_color=TEXT_SECONDARY,
                     anchor="w").pack(fill="x", pady=2)

        btn_row = ctk.CTkFrame(body, fg_color="transparent")
        btn_row.pack(fill="x", pady=(4, 0))
        MDTButton(btn_row, text="✓ FERMER", variant="amber", width=90, height=26,
                  command=lambda eid=event["id"]: self._close_event(eid)).pack(side="left", padx=(0, 6))
        MDTButton(btn_row, text="✕ SUPPRIMER", variant="danger", width=90, height=26,
                  command=lambda eid=event["id"]: self._delete_event(eid)).pack(side="left")

    def _refresh_users(self):
        for w in self.user_list.winfo_children():
            w.destroy()
        for u in store.get_all_users():
            self._build_user_row(u)

    def _build_user_row(self, user: dict):
        card = CardFrame(self.user_list)
        card.pack(fill="x", pady=3, padx=2)

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="x", padx=10, pady=7)

        role_colors = {"admin": "#F59E0B", "dispatcher": "#A78BFA", "officer": TEXT_ACCENT}
        ctk.CTkLabel(body, text=f"[{ROLE_LABELS.get(user['role'], user['role']).upper()}]", font=FONT_SMALL,
                     text_color=role_colors.get(user["role"], TEXT_ACCENT)).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(body, text=user["username"], font=FONT_HEADING,
                     text_color=TEXT_PRIMARY).pack(side="left")
        ctk.CTkLabel(body, text=user.get("callsign", ""), font=FONT_SMALL,
                     text_color=TEXT_SECONDARY).pack(side="left", padx=6)

        if user["id"] != self.user["id"]:
            MDTButton(body, text="✕", variant="danger", width=28, height=24,
                      command=lambda uid=user["id"]: self._delete_user(uid)).pack(side="right")
        else:
            ctk.CTkLabel(body, text="(vous)", font=FONT_SMALL,
                         text_color=TEXT_MUTED).pack(side="right")

    # ── Actions ───────────────────────────────────────────────────────────────

    def _create_event(self):
        title    = self.f_title.get().strip()
        location = self.f_location.get().strip()
        desc     = self.f_desc.get().strip()
        etype    = self.f_type.get()
        if not title or not location:
            self.create_event_error.configure(text="⚠  Le titre et le lieu sont requis.")
            return
        store.create_event(title, etype, location, desc, self.user["callsign"])
        self.create_event_error.configure(text="")
        self.f_title.delete(0, "end")
        self.f_location.delete(0, "end")
        self.f_desc.delete(0, "end")
        self._refresh_events()

    def _close_event(self, event_id: str):
        store.close_event(event_id)
        self._refresh_events()

    def _delete_event(self, event_id: str):
        store.delete_event(event_id)
        self._refresh_events()

    def _add_user(self):
        username = self.u_username.get().strip()
        password = self.u_password.get()
        callsign = self.u_callsign.get().strip()
        role_label = self.u_role.get()
        role     = next((k for k, v in ROLE_LABELS.items() if v == role_label), "officer")
        if not username or not password or not callsign:
            self.add_user_error.configure(text="⚠  Tous les champs sont requis.")
            return
        try:
            store.add_user(username, password, role, callsign)
            self.add_user_error.configure(text="")
            self.u_username.delete(0, "end")
            self.u_password.delete(0, "end")
            self.u_callsign.delete(0, "end")
            self._refresh_users()
        except ValueError as e:
            self.add_user_error.configure(text=f"⚠  {e}")

    def _delete_user(self, user_id: str):
        store.delete_user(user_id)
        self._refresh_users()
