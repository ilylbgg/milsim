"""
ER:LC MDT — Composants d'interface partagés
"""

import customtkinter as ctk
import tkinter as tk
from theme import *


class MDTButton(ctk.CTkButton):
    """Bouton MDT standard avec style prédéfini."""

    PRESETS = {
        "primary": {"fg_color": ACCENT_BLUE,   "hover_color": ACCENT_HOVER,  "text_color": TEXT_PRIMARY},
        "danger":  {"fg_color": "#7F1D1D",      "hover_color": STATUS_DANGER, "text_color": TEXT_PRIMARY},
        "success": {"fg_color": "#14532D",      "hover_color": STATUS_ACTIVE, "text_color": TEXT_PRIMARY},
        "ghost":   {"fg_color": "transparent",  "hover_color": BG_CARD,       "text_color": TEXT_SECONDARY,
                    "border_width": 1, "border_color": BORDER},
        "amber":   {"fg_color": "#713F12",      "hover_color": STATUS_IDLE,   "text_color": TEXT_PRIMARY},
    }

    def __init__(self, master, text="", variant="primary", **kwargs):
        preset = self.PRESETS.get(variant, self.PRESETS["primary"]).copy()
        preset.update(kwargs)
        # hauteur : l'appelant a priorité ; sinon valeur par défaut 32
        height = preset.pop("height", 32)
        super().__init__(
            master,
            text=text,
            font=FONT_LABEL,
            corner_radius=3,
            height=height,
            **preset,
        )


class SectionHeader(ctk.CTkLabel):
    def __init__(self, master, text, **kwargs):
        super().__init__(
            master,
            text=f"  {text}",
            font=FONT_SMALL,
            text_color=TEXT_MUTED,
            fg_color="transparent",
            anchor="w",
            **kwargs,
        )


class Divider(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, height=1, fg_color=BORDER, corner_radius=0, **kwargs)


class StatusBadge(ctk.CTkLabel):
    COLORS = {
        "active":  STATUS_ACTIVE,
        "closed":  STATUS_MUTED,
        "on-call": STATUS_ACTIVE,
        "idle":    STATUS_IDLE,
    }
    LABELS = {
        "active":  "ACTIF",
        "closed":  "FERMÉ",
        "on-call": "EN SERVICE",
        "idle":    "INACTIF",
    }

    def __init__(self, master, status: str, **kwargs):
        color = self.COLORS.get(status, STATUS_MUTED)
        text = self.LABELS.get(status, status.upper())
        super().__init__(
            master,
            text=f"● {text}",
            font=FONT_STATUS,
            text_color=color,
            fg_color="transparent",
            **kwargs,
        )


class EventTypeBadge(ctk.CTkLabel):
    TYPE_COLORS = {
        "Contrôle routier": "#1D4ED8",
        "Poursuite":      "#7C3AED",
        "Médical":        "#B45309",
        "Incendie":       "#B91C1C",
        "Code 4":         "#065F46",
        "Perturbation":   "#0E7490",
        "Autre":          "#374151",
    }

    def __init__(self, master, event_type: str, **kwargs):
        color = self.TYPE_COLORS.get(event_type, "#374151")
        super().__init__(
            master,
            text=f" {event_type} ",
            font=FONT_SMALL,
            text_color=TEXT_PRIMARY,
            fg_color=color,
            corner_radius=3,
            **kwargs,
        )


class InputField(ctk.CTkEntry):
    def __init__(self, master, placeholder="", **kwargs):
        super().__init__(
            master,
            placeholder_text=placeholder,
            font=FONT_BODY,
            fg_color=BG_INPUT,
            border_color=BORDER,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_MUTED,
            corner_radius=3,
            height=34,
            **kwargs,
        )


class CardFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=BG_CARD,
            corner_radius=4,
            border_width=1,
            border_color=BORDER,
            **kwargs,
        )


class ScrollableCardList(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color="transparent",
            scrollbar_button_color=ACCENT_DIM,
            scrollbar_button_hover_color=ACCENT_BLUE,
            **kwargs,
        )


class TopBar(ctk.CTkFrame):
    """Barre d'en-tête supérieure avec titre et informations utilisateur."""

    def __init__(self, master, user: dict, on_logout, **kwargs):
        super().__init__(
            master,
            fg_color=BG_HEADER,
            corner_radius=0,
            border_width=0,
            height=48,
            **kwargs,
        )
        self.pack_propagate(False)

        # Left — Logo / Title
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.pack(side="left", padx=12)

        ctk.CTkLabel(
            left,
            text="◈ MilSim [MDT]",
            font=("Consolas", 16, "bold"),
            text_color=ACCENT_BLUE,
        ).pack(side="left")

        ctk.CTkLabel(
            left,
            text="  TERMINAL DE DONNÉES MOBILES",
            font=("Consolas", 11),
            text_color=TEXT_SECONDARY,
        ).pack(side="left", pady=(2, 0))

        # Droite — informations utilisateur + déconnexion
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.pack(side="right", padx=12)

        role_color = {
            "admin":      "#F59E0B",
            "dispatcher": "#A78BFA",
            "officer":    TEXT_ACCENT,
        }.get(user.get("role", "officer"), TEXT_ACCENT)
        role_label = {
            "admin":      "ADMINISTRATEUR",
            "dispatcher": "RÉPARTITEUR",
            "officer":    "AGENT",
        }.get(user.get("role", "officer"), "AGENT")

        ctk.CTkLabel(
            right,
            text=f"[{role_label}]",
            font=FONT_SMALL,
            text_color=role_color,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkLabel(
            right,
            text=user.get("callsign", ""),
            font=FONT_LABEL,
            text_color=TEXT_PRIMARY,
        ).pack(side="left", padx=(0, 12))

        MDTButton(right, text="DÉCONNEXION", variant="ghost", width=90, height=26,
                  command=on_logout).pack(side="left")

        # Ligne de séparation inférieure
        Divider(self).place(relx=0, rely=1.0, relwidth=1.0, anchor="sw")
