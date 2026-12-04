"""Resource path resolution and unified window/brand icon helpers for CryptoEdu Pro."""

from __future__ import annotations

import ctypes
import os
import sys
import tkinter as tk

import customtkinter as ctk

_ICON_CACHE: dict[tuple[int, int], ctk.CTkImage | None] = {}
_APP_USER_MODEL_ID = "DevKAIDO.CryptoEduPro.V3"


def resource_path(relative_path: str) -> str:
    """Resolve data file paths seamlessly in both source and PyInstaller --onefile runs."""
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base_dir, relative_path)


def set_windows_app_user_model_id() -> None:
    """Ensure the Windows taskbar uses CryptoEdu-Pro's icon instead of python.exe's."""
    if not sys.platform.startswith("win"):
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(_APP_USER_MODEL_ID)
    except Exception:
        pass


def _apply_ico_and_photo(window) -> None:
    try:
        if not window.winfo_exists():
            return
    except Exception:
        return

    ico_path = resource_path("cryptoedu.ico")
    png_path = resource_path(os.path.join("docs", "cryptoedu-icon.png"))

    if sys.platform.startswith("win") and os.path.exists(ico_path):
        for fn in ("iconbitmap", "wm_iconbitmap"):
            try:
                getattr(window, fn)(ico_path)
            except Exception:
                pass

    if os.path.exists(png_path):
        try:
            photo = getattr(window, "_app_icon_photo", None)
            if photo is None:
                photo = tk.PhotoImage(file=png_path, master=window)
                window._app_icon_photo = photo
            window.wm_iconphoto(True, photo)
        except Exception:
            pass


def apply_window_icon(window) -> None:
    """Apply CryptoEdu-Pro's icon immediately and defend against CTk's delayed default override."""
    _apply_ico_and_photo(window)
    # CustomTkinter schedules an internal after(200, ...) default icon call on Windows;
    # re-applying right after keeps our bespoke icon on main windows and CTkToplevels.
    for delay_ms in (240, 550):
        try:
            window.after(delay_ms, lambda w=window: _apply_ico_and_photo(w))
        except Exception:
            pass


def load_brand_ctk_image(size: tuple[int, int] = (42, 42)) -> ctk.CTkImage | None:
    """Load the high-DPI transparent CryptoEdu-Pro squircle emblem for CTk widgets."""
    if size in _ICON_CACHE:
        return _ICON_CACHE[size]

    png_path = resource_path(os.path.join("docs", "cryptoedu-icon.png"))
    if not os.path.exists(png_path):
        _ICON_CACHE[size] = None
        return None

    try:
        from PIL import Image

        with Image.open(png_path) as im:
            rgba = im.convert("RGBA").copy()
        ctk_img = ctk.CTkImage(light_image=rgba, dark_image=rgba, size=size)
        _ICON_CACHE[size] = ctk_img
        return ctk_img
    except Exception:
        _ICON_CACHE[size] = None
        return None
