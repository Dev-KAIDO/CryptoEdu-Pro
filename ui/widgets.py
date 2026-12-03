# ui/widgets.py
"""Shared UI widgets for CryptoEdu Pro."""

import tkinter as tk

import customtkinter as ctk

from core.textutils import fix_bidi
from .styles import AppColors, AppFonts


class GlassDropdown(ctk.CTkFrame):
    """Frosted-glass styled, bilingual RTL/LTR dropdown menu without OS Menu flicker.

    Drop-in replacement for ``CTkOptionMenu`` supporting ``get()``, ``set()``,
    ``configure(values=...)``, ``apply_theme()``, and ``set_rtl()``.
    """

    _open_instance = None

    def __init__(
        self,
        master,
        values,
        command=None,
        theme=None,
        is_rtl=True,
        item_badges=None,
        height=38,
        **kwargs,
    ):
        T = theme or {}
        super().__init__(
            master,
            height=height,
            corner_radius=10,
            border_width=1,
            fg_color=T.get("BG_ELEVATED", T.get("BG_CARD", AppColors.BG_CARD)),
            border_color=T.get("BORDER_COLOR", AppColors.BORDER_COLOR),
            **kwargs,
        )
        self.grid_propagate(False)
        self.pack_propagate(False)

        self._theme = dict(T)
        self._values = list(values)
        self._current = self._values[0] if self._values else ""
        self._command = command
        self._is_rtl = is_rtl
        self._item_badges = dict(item_badges or {})
        self._is_open = False
        self._popup = None
        self._popup_canvas = None
        self._hover_idx = -1
        self._row_h = 36
        self._outside_bind_id = None
        self._escape_bind_id = None

        self._inner = ctk.CTkFrame(self, fg_color="transparent")
        self._inner.pack(fill="both", expand=True, padx=10, pady=4)

        self._badge_lbl = ctk.CTkLabel(
            self._inner,
            text="",
            font=("Segoe UI", 13, "bold"),
            width=20,
            text_color=T.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT),
        )
        self._value_lbl = ctk.CTkLabel(
            self._inner,
            text="",
            font=AppFonts.BUTTON_SMALL,
            text_color=T.get("TEXT_WHITE", AppColors.TEXT_WHITE),
        )
        self._arrow_lbl = ctk.CTkLabel(
            self._inner,
            text="\u25be",
            font=("Segoe UI", 13, "bold"),
            width=18,
            text_color=T.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT),
        )

        for widget in (self, self._inner, self._badge_lbl, self._value_lbl, self._arrow_lbl):
            widget.bind("<Button-1>", self._toggle)
            widget.bind("<Enter>", self._on_hover_in)
            widget.bind("<Leave>", self._on_hover_out)
            try:
                widget.configure(cursor="hand2")
            except Exception:
                pass

        self._layout_trigger()
        self._refresh_trigger_text()

    def _layout_trigger(self):
        self._badge_lbl.pack_forget()
        self._value_lbl.pack_forget()
        self._arrow_lbl.pack_forget()
        if self._is_rtl:
            self._badge_lbl.pack(side="right", padx=(4, 0))
            self._value_lbl.configure(anchor="e", justify="right")
            self._value_lbl.pack(side="right", fill="x", expand=True, padx=6)
            self._arrow_lbl.pack(side="left", padx=(0, 2))
        else:
            self._badge_lbl.pack(side="left", padx=(0, 4))
            self._value_lbl.configure(anchor="w", justify="left")
            self._value_lbl.pack(side="left", fill="x", expand=True, padx=6)
            self._arrow_lbl.pack(side="right", padx=(2, 0))

    def _format_text(self, text: str) -> str:
        if any("\u0600" <= ch <= "\u06ff" for ch in text):
            return fix_bidi(text)
        return text

    def _badge_for(self, value: str) -> tuple[str, str]:
        meta = self._item_badges.get(value)
        if isinstance(meta, tuple) and len(meta) == 2:
            return meta
        if isinstance(meta, str):
            return meta, self._theme.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT)
        return "\u25c8", self._theme.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT)

    def _refresh_trigger_text(self):
        glyph, col = self._badge_for(self._current)
        self._badge_lbl.configure(text=glyph, text_color=col)
        self._value_lbl.configure(text=self._format_text(self._current))

    def _on_hover_in(self, _event=None):
        T = self._theme
        try:
            super().configure(
                fg_color=T.get("BG_CARD_HOVER", AppColors.BG_CARD_HOVER),
                border_color=T.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT),
            )
        except Exception:
            pass

    def _on_hover_out(self, _event=None):
        if self._is_open:
            return
        T = self._theme
        try:
            super().configure(
                fg_color=T.get("BG_ELEVATED", T.get("BG_CARD", AppColors.BG_CARD)),
                border_color=T.get("BORDER_COLOR", AppColors.BORDER_COLOR),
            )
        except Exception:
            pass

    def get(self) -> str:
        return self._current

    def set(self, value: str):
        self._current = value
        self._refresh_trigger_text()
        self._sync_popup_selection()

    def configure(self, require_redraw=False, **kwargs):
        rebuild_popup = False
        if "values" in kwargs:
            self._values = list(kwargs.pop("values"))
            rebuild_popup = True
        if "item_badges" in kwargs:
            self._item_badges = dict(kwargs.pop("item_badges") or {})
            rebuild_popup = True
        if "is_rtl" in kwargs:
            self._is_rtl = bool(kwargs.pop("is_rtl"))
            self._layout_trigger()
            self._refresh_trigger_text()
            rebuild_popup = True
        # Ignore legacy CTkOptionMenu color kwargs gracefully while accepting frame kwargs
        for legacy in (
            "button_color",
            "button_hover_color",
            "dropdown_fg_color",
            "dropdown_hover_color",
            "fg_color",
            "border_color",
        ):
            kwargs.pop(legacy, None)
        if kwargs:
            super().configure(require_redraw=require_redraw, **kwargs)
        if rebuild_popup and self._popup is not None:
            self._destroy_popup()

    def apply_theme(self, theme: dict):
        self._theme = dict(theme)
        super().configure(
            fg_color=theme.get("BG_ELEVATED", theme["BG_CARD"]),
            border_color=theme["BORDER_COLOR"],
        )
        self._value_lbl.configure(text_color=theme["TEXT_WHITE"])
        self._arrow_lbl.configure(text_color=theme["PRIMARY_LIGHT"])
        self._refresh_trigger_text()
        if self._popup is not None:
            self._destroy_popup()

    def set_rtl(self, is_rtl: bool):
        if self._is_rtl != is_rtl:
            self._is_rtl = is_rtl
            self._layout_trigger()
            self._refresh_trigger_text()
            if self._popup is not None:
                self._destroy_popup()

    # ------------------------------------------------------------------
    # Floating frosted-glass Canvas overlay popup (instant, zero flicker)
    # ------------------------------------------------------------------
    @staticmethod
    def _rounded_rect(canvas: tk.Canvas, x1: float, y1: float, x2: float, y2: float, r: float, **kwargs):
        pts = (
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        )
        return canvas.create_polygon(pts, smooth=True, **kwargs)

    def _ensure_popup(self):
        if self._popup is not None and self._popup.winfo_exists():
            return
        T = self._theme
        root = self.winfo_toplevel()
        bg = T.get("BG_ELEVATED", T.get("BG_CARD", AppColors.BG_CARD))
        popup = ctk.CTkFrame(
            root,
            fg_color=bg,
            border_width=2,
            border_color=T.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT),
            corner_radius=12,
        )
        canvas = tk.Canvas(
            popup,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        canvas.pack(fill="both", expand=True, padx=6, pady=6)
        canvas.bind("<Motion>", self._on_popup_motion)
        canvas.bind("<Leave>", self._on_popup_leave)
        canvas.bind("<Button-1>", self._on_popup_click)
        self._popup = popup
        self._popup_canvas = canvas

    def _draw_popup_items(self, width: int):
        canvas = self._popup_canvas
        if canvas is None or not canvas.winfo_exists():
            return
        T = self._theme
        bg = T.get("BG_ELEVATED", T.get("BG_CARD", AppColors.BG_CARD))
        cw = max(180, width - 12)
        rh = self._row_h
        ch = max(rh, len(self._values) * rh + 8)
        canvas.configure(bg=bg, width=cw, height=ch)
        canvas.delete("all")
        # Subtle top frosted glass specular rim
        canvas.create_line(8, 1, cw - 8, 1, fill=T.get("BORDER_COLOR", AppColors.BORDER_COLOR))

        for idx, val in enumerate(self._values):
            y0 = 4 + idx * rh
            y1 = y0 + rh - 4
            is_sel = val == self._current
            is_hov = idx == self._hover_idx
            if is_hov:
                pill_bg = T.get("BG_CARD_HOVER", AppColors.BG_CARD_HOVER)
                pill_ol = T.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT)
            elif is_sel:
                pill_bg = T.get("PRIMARY_SUBTLE", T.get("BG_CARD", AppColors.BG_CARD))
                pill_ol = T.get("PRIMARY", AppColors.PRIMARY)
            else:
                pill_bg = T.get("BG_CARD", bg)
                pill_ol = bg

            self._rounded_rect(canvas, 2, y0, cw - 2, y1, 8, fill=pill_bg, outline=pill_ol, width=1)

            glyph, badge_col = self._badge_for(val)
            cy = (y0 + y1) / 2
            disp = self._format_text(val)
            txt_col = T.get("TEXT_WHITE", "#ffffff") if (is_sel or is_hov) else T.get("TEXT_LIGHT", AppColors.TEXT_LIGHT)

            if self._is_rtl:
                # Badge on right, text right-aligned, checkmark on left
                if glyph == "\u25cf":
                    canvas.create_oval(cw - 24, cy - 6, cw - 12, cy + 6, fill=badge_col, outline="#ffffff", width=1)
                else:
                    canvas.create_text(cw - 18, cy, text=glyph, font=("Segoe UI", 12), fill=badge_col)
                canvas.create_text(cw - 34, cy, text=disp, font=AppFonts.CAPTION_BOLD, fill=txt_col, anchor="e")
                if is_sel:
                    canvas.create_text(16, cy, text="\u2713", font=("Segoe UI", 12, "bold"), fill=T.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT))
            else:
                # Badge on left, text left-aligned, checkmark on right
                if glyph == "\u25cf":
                    canvas.create_oval(12, cy - 6, 24, cy + 6, fill=badge_col, outline="#ffffff", width=1)
                else:
                    canvas.create_text(18, cy, text=glyph, font=("Segoe UI", 12), fill=badge_col)
                canvas.create_text(34, cy, text=disp, font=AppFonts.CAPTION_BOLD, fill=txt_col, anchor="w")
                if is_sel:
                    canvas.create_text(cw - 16, cy, text="\u2713", font=("Segoe UI", 12, "bold"), fill=T.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT))

    def _on_popup_motion(self, event):
        idx = int((event.y - 4) // self._row_h)
        if idx < 0 or idx >= len(self._values):
            idx = -1
        if idx != self._hover_idx:
            self._hover_idx = idx
            if self._popup_canvas is not None:
                self._draw_popup_items(self._popup.winfo_width() or max(self.winfo_width(), 220))

    def _on_popup_leave(self, _event=None):
        if self._hover_idx != -1:
            self._hover_idx = -1
            if self._popup_canvas is not None and self._is_open:
                self._draw_popup_items(self._popup.winfo_width() or max(self.winfo_width(), 220))

    def _on_popup_click(self, event):
        idx = int((event.y - 4) // self._row_h)
        if 0 <= idx < len(self._values):
            self._choose(self._values[idx])

    def _sync_popup_selection(self):
        if self._is_open and self._popup_canvas is not None:
            self._draw_popup_items(self._popup.winfo_width() or max(self.winfo_width(), 220))

    def _destroy_popup(self):
        self._close_popup()
        if self._popup is not None:
            try:
                self._popup.destroy()
            except Exception:
                pass
            self._popup = None
            self._popup_canvas = None
            self._hover_idx = -1

    def _toggle(self, _event=None):
        if self._is_open:
            self._close_popup()
        else:
            self._open_popup()
        return "break"

    def _open_popup(self):
        if GlassDropdown._open_instance is not None and GlassDropdown._open_instance is not self:
            GlassDropdown._open_instance._close_popup()

        self._ensure_popup()
        self._hover_idx = -1

        root = self.winfo_toplevel()
        root_x = root.winfo_rootx()
        root_y = root.winfo_rooty()
        x = max(8, self.winfo_rootx() - root_x)
        w = max(self.winfo_width(), 236)
        est_h = len(self._values) * self._row_h + 16
        below_y = self.winfo_rooty() - root_y + self.winfo_height() + 4
        root_h = max(root.winfo_height(), 600)
        y = below_y if below_y + est_h <= root_h - 12 else max(12, self.winfo_rooty() - root_y - est_h - 4)

        self._popup.configure(width=w, height=est_h)
        self._draw_popup_items(w)
        self._popup.place(x=x, y=y)
        self._popup.tkraise()
        self._is_open = True
        GlassDropdown._open_instance = self
        self._arrow_lbl.configure(text="\u25b4")
        super().configure(border_color=self._theme.get("PRIMARY_LIGHT", AppColors.PRIMARY_LIGHT))

        self._outside_bind_id = root.bind("<Button-1>", self._on_root_click, add="+")
        self._escape_bind_id = root.bind("<Escape>", lambda _e: self._close_popup(), add="+")

    def _on_root_click(self, event):
        if not self._is_open or self._popup is None:
            return
        w = event.widget
        if self._is_descendant(w, self) or self._is_descendant(w, self._popup):
            return
        self._close_popup()

    @staticmethod
    def _is_descendant(widget, ancestor) -> bool:
        cur = widget
        while cur is not None:
            if cur == ancestor:
                return True
            cur = getattr(cur, "master", None)
        return False

    def _close_popup(self):
        if not self._is_open:
            return
        self._is_open = False
        if GlassDropdown._open_instance is self:
            GlassDropdown._open_instance = None
        if self._popup is not None:
            try:
                self._popup.place_forget()
            except Exception:
                pass
        try:
            self._arrow_lbl.configure(text="\u25be")
            self._on_hover_out()
        except Exception:
            pass
        try:
            root = self.winfo_toplevel()
            if self._outside_bind_id:
                root.unbind("<Button-1>", self._outside_bind_id)
            if self._escape_bind_id:
                root.unbind("<Escape>", self._escape_bind_id)
        except Exception:
            pass
        self._outside_bind_id = None
        self._escape_bind_id = None

    def _choose(self, value: str):
        self._close_popup()
        self.set(value)
        if self._command is not None:
            self._command(value)


class StatusBar(ctk.CTkFrame):
    """Theme- and RTL-aware bottom status bar."""

    def __init__(self, master, theme=None, is_rtl=True, **kwargs):
        T = theme or {}
        super().__init__(master, height=38, **kwargs)
        self.configure(fg_color=T.get("BG_CARD", AppColors.BG_CARD), corner_radius=0)
        self.grid_propagate(False)
        self._theme = T
        self._is_rtl = is_rtl
        self._char_count = 0
        self._word_count = 0

        self.top_border = ctk.CTkFrame(
            self, height=1, fg_color=T.get("BORDER_COLOR", AppColors.BORDER_COLOR), corner_radius=0
        )
        self.top_border.pack(side="top", fill="x")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True)
        self._body = body

        self.status_frame = ctk.CTkFrame(body, fg_color="transparent")
        self.status_dot = ctk.CTkLabel(
            self.status_frame,
            text="\u25cf",
            font=AppFonts.MICRO,
            text_color=T.get("SUCCESS", AppColors.SUCCESS),
        )
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="جاهز" if is_rtl else "Ready",
            font=AppFonts.SMALL,
            text_color=T.get("TEXT_LIGHT", AppColors.TEXT_LIGHT),
        )

        self.count_frame = ctk.CTkFrame(body, fg_color="transparent")
        self.char_label = ctk.CTkLabel(
            self.count_frame,
            text="",
            font=AppFonts.SMALL,
            text_color=T.get("TEXT_GRAY", AppColors.TEXT_GRAY),
        )
        self.word_label = ctk.CTkLabel(
            self.count_frame,
            text="",
            font=AppFonts.SMALL,
            text_color=T.get("TEXT_GRAY", AppColors.TEXT_GRAY),
        )

        self._layout_direction()
        self.set_count(0, 0)

    def _layout_direction(self):
        self.status_frame.pack_forget()
        self.count_frame.pack_forget()
        self.status_dot.pack_forget()
        self.status_label.pack_forget()
        self.char_label.pack_forget()
        self.word_label.pack_forget()

        if self._is_rtl:
            self.status_frame.pack(side="right", padx=16, pady=6)
            self.status_dot.pack(side="right", padx=(6, 0))
            self.status_label.pack(side="right")

            self.count_frame.pack(side="left", padx=16, pady=6)
            self.char_label.pack(side="left", padx=(0, 14))
            self.word_label.pack(side="left")
        else:
            self.status_frame.pack(side="left", padx=16, pady=6)
            self.status_dot.pack(side="left", padx=(0, 6))
            self.status_label.pack(side="left")

            self.count_frame.pack(side="right", padx=16, pady=6)
            self.char_label.pack(side="right", padx=(14, 0))
            self.word_label.pack(side="right")

    def apply_theme(self, theme):
        self._theme = theme
        self.configure(fg_color=theme["BG_CARD"])
        self.top_border.configure(fg_color=theme["BORDER_COLOR"])
        self.status_label.configure(text_color=theme["TEXT_LIGHT"])
        self.char_label.configure(text_color=theme["TEXT_GRAY"])
        self.word_label.configure(text_color=theme["TEXT_GRAY"])

    def set_language(self, is_rtl, ready_text=None):
        self._is_rtl = is_rtl
        self._layout_direction()
        self.set_count(self._char_count, self._word_count)
        if ready_text:
            self.set_status(ready_text)

    def set_status(self, text, color=None):
        """Update status text and indicator dot color."""
        status_color = color or self._theme.get("SUCCESS", AppColors.SUCCESS)
        text_color = self._theme.get("TEXT_LIGHT", AppColors.TEXT_LIGHT)
        clean_text = text.replace("\u2705", "").strip()
        if self._is_rtl:
            clean_text = fix_bidi(clean_text)
        self.status_label.configure(text=clean_text, text_color=text_color)
        self.status_dot.configure(text_color=status_color)

    def set_count(self, count, word_count=0):
        """Update character and word counters."""
        self._char_count = count
        self._word_count = word_count
        if self._is_rtl:
            self.char_label.configure(text=fix_bidi(f"\U0001f4dd {count} حرف"))
            self.word_label.configure(text=fix_bidi(f"\U0001f4c4 {word_count} كلمة"))
        else:
            self.char_label.configure(text=f"\U0001f4dd {count} chars")
            self.word_label.configure(text=f"\U0001f4c4 {word_count} words")
