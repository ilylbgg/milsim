"""
ER:LC MDT - Étape 1 : Sans serveur local
Point d'entrée
"""

import customtkinter as ctk
from app import MDTApp

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = MDTApp()
    app.mainloop()
