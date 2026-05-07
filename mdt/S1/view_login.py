"""
ER:LC MDT — Vue de connexion
"""

import customtkinter as ctk
from theme import *
from widgets import MDTButton, InputField


class LoginView(ctk.CTkFrame):

    def __init__(self, master, on_login_success, **kwargs):
        super().__init__(master, fg_color=BG_ROOT, corner_radius=0, **kwargs)
        self.on_login_success = on_login_success
        self._build()

    def _build(self):
        # ── Centrage plein écran via grid ────────────────────────────────────
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.grid(row=0, column=0)   # grid centres it inside the weighted cell

        # ── Carte centrée ──────────────────────────────────────────────────────
        card = ctk.CTkFrame(
            wrapper,
            fg_color=BG_PANEL,
            corner_radius=6,
            border_width=1,
            border_color=BORDER,
        )
        card.pack(padx=0, pady=0)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=32, pady=32)

        # ── Ligne du logo ─────────────────────────────────────────────────────
        logo_row = ctk.CTkFrame(inner, fg_color="transparent")
        logo_row.pack(pady=(0, 4))

        ctk.CTkLabel(
            logo_row,
            text="◈",
            font=("Consolas", 36, "bold"),
            text_color=ACCENT_BLUE,
        ).pack(side="left")

        ctk.CTkLabel(
            logo_row,
            text=" MilSim [MDT]",
            font=("Consolas", 30, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(side="left", pady=(4, 0))

        ctk.CTkLabel(
            inner,
            text="TERMINAL DE DONNÉES MOBILES",
            font=("Consolas", 10),
            text_color=TEXT_MUTED,
        ).pack()

        # ── Séparateur ─────────────────────────────────────────────────────────
        ctk.CTkFrame(inner, height=1, fg_color=BORDER, width=296).pack(pady=20)

        ctk.CTkLabel(
            inner,
            text="AUTHENTIFICATION AGENT",
            font=("Consolas", 11, "bold"),
            text_color=TEXT_SECONDARY,
            anchor="w",
            width=296,
        ).pack(anchor="w", pady=(0, 12))

        # ── Nom d'utilisateur ──────────────────────────────────────────────────
        ctk.CTkLabel(inner, text="NOM D'UTILISATEUR", font=FONT_SMALL,
                     text_color=TEXT_MUTED, anchor="w", width=296).pack(anchor="w")
        self.username_entry = InputField(inner, placeholder="Entrez le nom d'utilisateur", width=296)
        self.username_entry.pack(pady=(2, 10))

        # ── Mot de passe ───────────────────────────────────────────────────────
        ctk.CTkLabel(inner, text="MOT DE PASSE", font=FONT_SMALL,
                     text_color=TEXT_MUTED, anchor="w", width=296).pack(anchor="w")
        self.password_entry = InputField(inner, placeholder="Entrez le mot de passe",
                                         show="●", width=296)
        self.password_entry.pack(pady=(2, 4))

        # ── Étiquette d'erreur ──────────────────────────────────────────────────
        self.error_label = ctk.CTkLabel(
            inner, text="", font=FONT_SMALL, text_color=STATUS_DANGER,
            fg_color="transparent", anchor="w", width=296,
        )
        self.error_label.pack(anchor="w", pady=(0, 12))

        # ── Bouton de connexion ───────────────────────────────────────────────
        MDTButton(inner, text="▶  AUTHENTIFIER", variant="primary",
                  height=38, width=296, command=self._attempt_login).pack()

        # ── Pied de page ───────────────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="\nL'accès non autorisé est un délit.",
            font=("Consolas", 9),
            text_color=TEXT_MUTED,
        ).pack()

        # ── Raccourcis clavier ────────────────────────────────────────────────
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        self.password_entry.bind("<Return>", lambda e: self._attempt_login())
        self.after(100, self.username_entry.focus)

    # ── Authentification ──────────────────────────────────────────────────────

    def _attempt_login(self):
        import store
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            self.error_label.configure(text="⚠  Tous les champs sont requis.")
            return

        try:
            user = store.login(username, password)
        except Exception as e:
            self.error_label.configure(text=f"⚠  Erreur : {e}")
            return

        if user:
            self.error_label.configure(text="")
            self.on_login_success(user)
        else:
            self.error_label.configure(text="⚠  Identifiants invalides.")
            self.password_entry.delete(0, "end")
            self.password_entry.focus()
