"""Key-field construction, RTL/LTR layout, and theme support for CryptoEdu Pro."""

import customtkinter as ctk

from core.registry import get_algorithm
from ui.styles import AppFonts


class KeyFieldsMixin:
    def update_keys(self):
        T = self._T
        is_rtl = self.language_manager.is_rtl
        side = "right" if is_rtl else "left"

        for index in range(1, 5):
            setattr(self, f"key{index}", None)
        for widget in self.key_frame.winfo_children():
            widget.destroy()

        t = self.language_manager.current
        spec = get_algorithm(self.current_cipher)
        use_mono = spec.normalize_binary or spec.name in ("RSA", "DiffieHellman", "Affine", "Caesar")

        entry_style = {
            "font": AppFonts.CODE if use_mono else AppFonts.BODY,
            "fg_color": T["BG_INPUT"],
            "text_color": T["TEXT_WHITE"],
            "border_width": 2,
            "border_color": T["BORDER_COLOR"],
            "corner_radius": 8,
            "height": 36,
        }
        label_style = {"font": AppFonts.BODY_BOLD, "text_color": T["TEXT_LIGHT"]}

        self._key_labels = []
        self._key_notes = []

        fields = list(enumerate(spec.key_fields, start=1))
        rows = [fields[i:i + 2] for i in range(0, len(fields), 2)] if len(fields) > 2 else [fields]

        for row_idx, row_fields in enumerate(rows):
            row_frame = ctk.CTkFrame(self.key_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=(0, 6 if row_idx < len(rows) - 1 else 0))

            for pos_idx, (index, field) in enumerate(row_fields):
                label = t.get(field.label_key, field.name)
                lbl_text = f"{label}:"
                if is_rtl:
                    lbl_text = self._fb(lbl_text)
                lbl = ctk.CTkLabel(row_frame, text=lbl_text, **label_style)
                lbl.pack(side=side, padx=(4, 6) if is_rtl else (4 if pos_idx == 0 else 12, 4))
                self._key_labels.append(lbl)

                entry = ctk.CTkEntry(
                    row_frame,
                    width=field.width,
                    placeholder_text=field.localized_placeholder(self.lang),
                    **entry_style,
                )
                entry.insert(0, field.default)
                entry.pack(side=side, padx=(6, 4) if is_rtl else (0, 6))
                setattr(self, f"key{index}", entry)

                note_raw = field.localized_note(self.lang)
                if note_raw:
                    note_txt = self._fb(note_raw) if is_rtl else note_raw
                    note_lbl = ctk.CTkLabel(
                        row_frame,
                        text=note_txt,
                        font=AppFonts.CAPTION,
                        text_color=T["TEXT_MUTED"],
                    )
                    note_lbl.pack(side=side, padx=(10, 2) if is_rtl else (0, 10))
                    self._key_notes.append(note_lbl)

    def _apply_theme_keys(self):
        T = self._T
        for index in range(1, 5):
            entry = getattr(self, f"key{index}", None)
            if entry is not None:
                try:
                    entry.configure(
                        fg_color=T["BG_INPUT"],
                        text_color=T["TEXT_WHITE"],
                        border_color=T["BORDER_COLOR"],
                    )
                except Exception:
                    pass
        for lbl in getattr(self, "_key_labels", ()):
            try:
                lbl.configure(text_color=T["TEXT_LIGHT"])
            except Exception:
                pass
        for note in getattr(self, "_key_notes", ()):
            try:
                note.configure(text_color=T["TEXT_MUTED"])
            except Exception:
                pass

    def get_key_values(self):
        """Return current key-field values without exposing widget details to callers."""
        return tuple(
            field.get() if field is not None else ""
            for field in (getattr(self, f"key{index}", None) for index in range(1, 5))
        )
