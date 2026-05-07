"""
ER:LC MDT — Vue Événements (tableau de bord agent)
"""

import customtkinter as ctk
from theme import *
from widgets import MDTButton, CardFrame, ScrollableCardList, EventTypeBadge, Divider
import store


class EventsView(ctk.CTkFrame):

    def __init__(self, master, user: dict, **kwargs):
        super().__init__(master, fg_color=BG_ROOT, corner_radius=0, **kwargs)
        self.user = user
        self._build()
        self.refresh()

    def _build(self):
        # ── Barre d'en-tête ─────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=0, height=42)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        ctk.CTkLabel(hdr, text="ÉVÉNEMENTS ACTIFS", font=FONT_HEADING,
                     text_color=TEXT_PRIMARY).pack(side="left", padx=14)

        MDTButton(hdr, text="⟳  ACTUALISER", variant="ghost",
                  width=100, height=28, command=self.refresh).pack(side="right", padx=10, pady=7)

        Divider(self).pack(fill="x")

        # ── Bandeau d'état ─────────────────────────────────────────────────────
        self.status_strip = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0,
                                          border_width=0, height=38)
        self.status_strip.pack(fill="x", padx=12, pady=(10, 0))
        self.status_strip.pack_propagate(False)

        self.call_status_label = ctk.CTkLabel(
            self.status_strip, text="◌  Aucun appel attribué",
            font=FONT_LABEL, text_color=TEXT_MUTED,
        )
        self.call_status_label.pack(side="left", padx=12)

        self.leave_btn = MDTButton(
            self.status_strip, text="⊗  QUITTER L'APPEL", variant="danger",
            width=130, height=28, command=self._leave_call,
        )
        # hidden by default — shown when on a call

        # ── Liste d'événements déroulante ──────────────────────────────────────
        self.event_list = ScrollableCardList(self)
        self.event_list.pack(fill="both", expand=True, padx=12, pady=8)

        self.empty_label = ctk.CTkLabel(
            self.event_list, text="Aucun événement actif.",
            font=FONT_BODY, text_color=TEXT_MUTED,
        )

    # ── Actualiser ───────────────────────────────────────────────────────────

    def refresh(self):
        for w in self.event_list.winfo_children():
            if w is not self.empty_label:
                w.destroy()

        events       = store.get_events()
        active       = [e for e in events if e["status"] == "active"]
        current_call = store.get_user_current_call(self.user["id"])

        # Bandeau d'état
        if current_call:
            ev    = next((e for e in active if e["id"] == current_call), None)
            label = f"● EN SERVICE  —  {ev['title']}" if ev else "● EN SERVICE"
            self.call_status_label.configure(text=label, text_color=STATUS_ACTIVE)
            self.leave_btn.pack(side="right", padx=8, pady=5)
        else:
            self.call_status_label.configure(text="◌  Aucun appel attribué",
                                              text_color=TEXT_MUTED)
            self.leave_btn.pack_forget()

        if not active:
            self.empty_label.pack(pady=40)
            return
        self.empty_label.pack_forget()

        for event in active:
            self._build_event_card(event, current_call)

    def _build_event_card(self, event: dict, current_call):
        card = CardFrame(self.event_list)
        card.pack(fill="x", pady=4, padx=2)

        # Colour stripe + body side by side
        stripe_color = EventTypeBadge.TYPE_COLORS.get(event["type"], "#374151")
        stripe = ctk.CTkFrame(card, width=5, fg_color=stripe_color, corner_radius=0, height=90)
        stripe.pack(side="left", fill="y")

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(side="left", fill="both", expand=True, padx=10, pady=4)

        # Row 1 — title + badge + member count
        row1 = ctk.CTkFrame(body, fg_color="transparent")
        row1.pack(fill="x", pady=(4, 0))

        ctk.CTkLabel(row1, text=event["title"], font=FONT_HEADING,
                     text_color=TEXT_PRIMARY).pack(side="left")
        EventTypeBadge(row1, event["type"]).pack(side="left", padx=6)
        ctk.CTkLabel(row1, text=f"👥 {len(event.get('members', []))}",
                     font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(side="right")

        # Row 2 — location + description
        row2 = ctk.CTkFrame(body, fg_color="transparent")
        row2.pack(fill="x", pady=(1, 0))

        ctk.CTkLabel(row2, text=f"📍 {event['location']}",
                     font=FONT_SMALL, text_color=TEXT_ACCENT).pack(side="left")
        if event.get("description"):
            desc = event["description"][:60] + ("…" if len(event["description"]) > 60 else "")
            ctk.CTkLabel(row2, text=f"  ·  {desc}",
                         font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(side="left")

        # Row 3 — timestamp + action button
        row3 = ctk.CTkFrame(body, fg_color="transparent")
        row3.pack(fill="x", pady=(2, 0))

        ctk.CTkLabel(row3, text=f"Créé à {event['created_at']}  ·  par {event['created_by']}",
                     font=FONT_SMALL, text_color=TEXT_MUTED).pack(side="left")

        is_on_this = current_call == event["id"]

        if is_on_this:
            MDTButton(row3, text="✓  SUR CET APPEL", variant="success",
                      width=140, height=24, state="disabled").pack(side="right", padx=10)
        elif current_call is not None:
            MDTButton(row3, text="OCCUPÉ", variant="ghost",
                      width=80, height=24, state="disabled").pack(side="right", padx=10)
        else:
            MDTButton(row3, text="▶  Rejoindre l'appel", variant="primary",
                      width=120, height=24,
                      command=lambda eid=event["id"]: self._join_call(eid)).pack(side="right", padx=10)

    # ── Actions ───────────────────────────────────────────────────────────────

    def _join_call(self, event_id: str):
        ok = store.join_call(self.user["id"], event_id)
        if not ok:
            self._toast("⚠  Vous êtes déjà sur un appel. Quittez-le d'abord.")
        self.refresh()

    def _leave_call(self):
        current = store.get_user_current_call(self.user["id"])
        if current:
            store.leave_call(self.user["id"], current)
        self.refresh()

    def _toast(self, message: str):
        toast = ctk.CTkToplevel(self)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        toast.configure(fg_color=BG_CARD)
        ctk.CTkLabel(toast, text=message, font=FONT_BODY,
                     text_color=STATUS_DANGER, fg_color="transparent").pack(padx=16, pady=10)
        self.update_idletasks()
        x = self.winfo_rootx() + self.winfo_width() - 320
        y = self.winfo_rooty() + self.winfo_height() - 70
        toast.geometry(f"300x40+{x}+{y}")
        toast.after(2500, toast.destroy)
