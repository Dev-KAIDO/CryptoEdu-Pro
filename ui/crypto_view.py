"""Main encryption-tab construction and responsive RTL/LTR layout for CryptoEdu Pro."""

import customtkinter as ctk

from core.alphabet import ARABIC_INDEX, LATIN_INDEX, is_arabic_text, normalize_arabic
from core.registry import get_algorithm
from core.textutils import fix_bidi
from ui.app_icon import load_brand_ctk_image
from ui.styles import AppFonts, AppSizes


class CryptoViewMixin:
    def setup_crypto_tab(self):
        if getattr(self, "_crypto_built", False):
            self._update_crypto_labels()
            return
        T = self._T
        t = self.language_manager.current

        for widget in self.tab_crypto.winfo_children():
            widget.destroy()

        # Header
        header_frame = ctk.CTkFrame(self.tab_crypto, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(10, 4))
        self._header_frame = header_frame

        header_img = load_brand_ctk_image((38, 38))
        self._header_has_image = header_img is not None
        self._title_icon_box = ctk.CTkFrame(
            header_frame,
            fg_color=T["BG_CARD"] if self._header_has_image else T["PRIMARY"],
            border_width=1 if self._header_has_image else 0,
            border_color=T["PRIMARY"],
            corner_radius=12,
            width=48,
            height=48,
        )
        self._title_icon_box.pack_propagate(False)
        if header_img is not None:
            ctk.CTkLabel(self._title_icon_box, text="", image=header_img).pack(expand=True)
        else:
            ctk.CTkLabel(self._title_icon_box, text="\U0001f510", font=("Segoe UI", 22)).pack(expand=True)

        self._title_text_frame = ctk.CTkFrame(header_frame, fg_color="transparent")

        cipher_name = t[self.current_cipher.lower()]
        self.cipher_title_label = ctk.CTkLabel(
            self._title_text_frame,
            text=cipher_name,
            font=AppFonts.TITLE_AR,
            text_color=T["TEXT_WHITE"],
        )
        self.cipher_title_label.pack(fill="x")

        self.cipher_desc_label = ctk.CTkLabel(
            self._title_text_frame,
            text=t[f"desc_{self.current_cipher.lower()}"],
            font=AppFonts.CAPTION,
            text_color=T["TEXT_GRAY"],
        )
        self.cipher_desc_label.pack(fill="x")

        self.security_notice_label = ctk.CTkLabel(
            self._title_text_frame,
            text="",
            font=AppFonts.MICRO_BOLD,
            text_color=T["WARNING_LIGHT"],
        )
        self.security_notice_label.pack(fill="x", pady=(3, 0))

        # Input Card
        self._input_card = ctk.CTkFrame(
            self.tab_crypto,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._input_card.pack(fill="both", expand=True, padx=20, pady=5)

        input_header = ctk.CTkFrame(self._input_card, fg_color="transparent")
        input_header.pack(fill="x", padx=16, pady=(8, 4))

        self.input_label = ctk.CTkLabel(
            input_header,
            text="\U0001f4dd " + t["input_text"],
            font=AppFonts.CARD_TITLE,
            text_color=T["TEXT_LIGHT"],
        )
        self.input_char_count = ctk.CTkLabel(
            input_header,
            text="0",
            font=AppFonts.STAT_NUMBER,
            text_color=T["PRIMARY_LIGHT"],
        )

        self.input_hint_label = ctk.CTkLabel(
            self._input_card,
            text="",
            font=AppFonts.CAPTION,
            text_color=T["INFO_LIGHT"],
            wraplength=760,
        )
        self.input_hint_label.pack(fill="x", padx=16, pady=(0, 6))

        self.input_box = ctk.CTkTextbox(
            self._input_card,
            height=90,
            font=AppFonts.BODY,
            fg_color=T["BG_INPUT"],
            text_color=T["TEXT_WHITE"],
            border_width=2,
            border_color=T["BORDER_COLOR"],
            corner_radius=10,
            wrap="word",
        )
        self.input_box.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        self.input_box.bind("<KeyRelease>", self.update_char_count)
        self.input_box.bind("<KeyRelease>", lambda e: self._close_analysis_page(), add="+")

        self._stats_canvas = ctk.CTkCanvas(
            self._input_card,
            height=54,
            bg=T["BG_INPUT"],
            highlightthickness=0,
            bd=0,
        )
        self._stats_canvas.pack(fill="x", padx=16, pady=(0, 8))
        self._stats_canvas.bind("<Configure>", lambda e: self._update_text_stats())
        self._last_stats_sig = None
        self._active_box_font = AppFonts.BODY
        self._last_header_rtl = None
        self._last_btn_rtl = None

        # Key Card
        self._key_card = ctk.CTkFrame(
            self.tab_crypto,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._key_card.pack(fill="x", padx=20, pady=5)

        key_header = ctk.CTkFrame(self._key_card, fg_color="transparent")
        key_header.pack(fill="x", padx=16, pady=(8, 4))

        self.key_label = ctk.CTkLabel(
            key_header,
            text="\U0001f511 " + t["key"],
            font=AppFonts.CARD_TITLE,
            text_color=T["TEXT_LIGHT"],
        )

        self.key_frame = ctk.CTkFrame(self._key_card, fg_color="transparent")
        self.key_frame.pack(fill="x", padx=16, pady=(0, 8))
        self.update_keys()

        # Action Buttons Bar
        btn_frame = ctk.CTkFrame(self.tab_crypto, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=5)

        main_btn_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        main_btn_frame.pack(fill="x")
        self._main_btn_frame = main_btn_frame

        self.encrypt_btn = ctk.CTkButton(
            main_btn_frame,
            text="\U0001f512 " + t["encrypt"],
            command=self.run_encrypt,
            width=142,
            height=AppSizes.BUTTON_HEIGHT,
            font=AppFonts.BUTTON,
            fg_color=T["SUCCESS"],
            hover_color=T["SUCCESS_LIGHT"],
            text_color="#ffffff",
            corner_radius=AppSizes.BUTTON_RADIUS,
        )

        self.decrypt_btn = ctk.CTkButton(
            main_btn_frame,
            text="\U0001f513 " + t["decrypt"],
            command=self.run_decrypt,
            width=142,
            height=AppSizes.BUTTON_HEIGHT,
            font=AppFonts.BUTTON,
            fg_color=T["WARNING"],
            hover_color=T["WARNING_LIGHT"],
            text_color="#111827",
            corner_radius=AppSizes.BUTTON_RADIUS,
        )

        self.analysis_btn = ctk.CTkButton(
            main_btn_frame,
            text="\U0001f50d " + t["analysis"],
            command=self._show_analysis,
            width=126,
            height=AppSizes.BUTTON_HEIGHT,
            font=AppFonts.BUTTON,
            fg_color=T["PRIMARY"],
            hover_color=T["PRIMARY_LIGHT"],
            text_color="#ffffff",
            corner_radius=AppSizes.BUTTON_RADIUS,
        )

        self._btn_divider = ctk.CTkFrame(main_btn_frame, width=2, height=28, fg_color=T["BORDER_COLOR"])

        self.copy_btn = ctk.CTkButton(
            main_btn_frame,
            text="\U0001f4cb " + t["copy"],
            command=self.copy_result,
            width=108,
            height=AppSizes.BUTTON_HEIGHT,
            font=AppFonts.BUTTON,
            fg_color=T["BG_CARD"],
            hover_color=T["BG_CARD_HOVER"],
            text_color=T["TEXT_LIGHT"],
            border_width=1,
            border_color=T["BORDER_COLOR"],
            corner_radius=AppSizes.BUTTON_RADIUS,
        )

        self.clear_btn = ctk.CTkButton(
            main_btn_frame,
            text="\U0001f5d1\ufe0f " + t["clear"],
            command=self.clear_texts,
            width=108,
            height=AppSizes.BUTTON_HEIGHT,
            font=AppFonts.BUTTON,
            fg_color=T["ERROR"],
            hover_color=T["ERROR_LIGHT"],
            text_color="#ffffff",
            corner_radius=AppSizes.BUTTON_RADIUS,
        )

        self.swap_btn = ctk.CTkButton(
            main_btn_frame,
            text="\U0001f504",
            command=self.swap_texts,
            width=44,
            height=AppSizes.BUTTON_HEIGHT,
            font=("Segoe UI", 16),
            fg_color=T["SECONDARY"],
            hover_color=T["PRIMARY_LIGHT"],
            text_color="#082f49",
            corner_radius=AppSizes.BUTTON_RADIUS,
        )

        self._swap_arrow_label = ctk.CTkLabel(
            main_btn_frame,
            text="\u21c5",
            font=("Segoe UI", 15, "bold"),
            text_color=T["TEXT_GRAY"],
        )

        # Output Card
        self._output_card = ctk.CTkFrame(
            self.tab_crypto,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._output_card.pack(fill="both", expand=True, padx=20, pady=(5, 10))

        output_header = ctk.CTkFrame(self._output_card, fg_color="transparent")
        output_header.pack(fill="x", padx=16, pady=(8, 4))

        self.output_label = ctk.CTkLabel(
            output_header,
            text="\u2728 " + t["output_text"],
            font=AppFonts.CARD_TITLE,
            text_color=T["TEXT_LIGHT"],
        )

        self.output_box = ctk.CTkTextbox(
            self._output_card,
            height=104,
            font=AppFonts.BODY,
            fg_color=T["BG_INPUT"],
            text_color=T["SUCCESS_LIGHT"],
            border_width=2,
            border_color=T["BORDER_COLOR"],
            corner_radius=10,
            wrap="word",
        )
        self.output_box.pack(fill="both", expand=True, padx=16, pady=(0, 10))

        self._build_analysis_section()
        self._layout_crypto_headers()
        self._layout_main_buttons()
        self._update_crypto_labels()

    def _layout_crypto_headers(self):
        is_rtl = self.language_manager.is_rtl
        if getattr(self, "_last_header_rtl", None) == is_rtl:
            return
        self._last_header_rtl = is_rtl
        side = "right" if is_rtl else "left"
        other = "left" if is_rtl else "right"
        anchor = "e" if is_rtl else "w"
        justify = "right" if is_rtl else "left"

        if hasattr(self, "_title_icon_box") and hasattr(self, "_title_text_frame"):
            self._title_icon_box.pack_forget()
            self._title_text_frame.pack_forget()
            self._title_icon_box.pack(side=side)
            self._title_text_frame.pack(side=side, padx=14, fill="x", expand=True)

        for attr in ("cipher_title_label", "cipher_desc_label", "security_notice_label", "input_hint_label"):
            lbl = getattr(self, attr, None)
            if lbl is not None:
                lbl.configure(anchor=anchor, justify=justify)

        if hasattr(self, "input_label") and hasattr(self, "input_char_count"):
            self.input_label.pack_forget()
            self.input_char_count.pack_forget()
            self.input_label.pack(side=side)
            self.input_char_count.pack(side=other)

        if hasattr(self, "key_label"):
            self.key_label.pack_forget()
            self.key_label.pack(side=side)

        if hasattr(self, "output_label"):
            self.output_label.pack_forget()
            self.output_label.pack(side=side)

        if hasattr(self, "_layout_analysis_bar"):
            self._layout_analysis_bar()

    def _layout_main_buttons(self):
        """Arrange action buttons according to reading direction."""
        needed = (
            "encrypt_btn",
            "decrypt_btn",
            "analysis_btn",
            "copy_btn",
            "clear_btn",
            "swap_btn",
            "_btn_divider",
            "_swap_arrow_label",
        )
        if not all(hasattr(self, a) for a in needed):
            return
        rtl = self.language_manager.is_rtl
        if getattr(self, "_last_btn_rtl", None) == rtl:
            return
        self._last_btn_rtl = rtl
        side = "right" if rtl else "left"
        other = "left" if rtl else "right"
        pad = (8, 0) if rtl else (0, 8)
        for widget, widget_pad in (
            (self.encrypt_btn, pad),
            (self.decrypt_btn, pad),
            (self.analysis_btn, pad),
            (self._btn_divider, (8, 8)),
            (self.copy_btn, pad),
            (self.clear_btn, (0, 0)),
        ):
            widget.pack_forget()
            widget.pack(side=side, padx=widget_pad)
        self.swap_btn.pack_forget()
        self.swap_btn.pack(side=other)
        self._swap_arrow_label.pack_forget()
        self._swap_arrow_label.pack(side=other, padx=6)

    def _sync_cipher_textbox_fonts(self):
        try:
            spec = get_algorithm(self.current_cipher)
            use_mono = spec.normalize_binary or spec.name == "RSA"
            font = AppFonts.CODE_LARGE if use_mono else ("Segoe UI", 14)
            if getattr(self, "_active_box_font", None) == font:
                return
            self._active_box_font = font
            if hasattr(self, "input_box"):
                self.input_box.configure(font=font)
            if hasattr(self, "output_box"):
                self.output_box.configure(font=font)
        except Exception:
            pass

    def _update_text_stats(self, event=None):
        """Draw live character frequency bars for input text (Arabic 28 / English 26)."""
        canvas = getattr(self, "_stats_canvas", None)
        if canvas is None:
            return
        try:
            if not canvas.winfo_exists():
                return
            try:
                text = self.input_box.get("1.0", "end-1c")
            except Exception:
                return
            T = self._T
            is_rtl = self.language_manager.is_rtl
            h = 54
            w = max(int(canvas.winfo_width() or 0), int(canvas.winfo_reqwidth() or 0), 360)
            sig = (w, text, self.current_theme_name, self.lang)
            if getattr(self, "_last_stats_sig", None) == sig:
                return
            self._last_stats_sig = sig
            canvas.delete("all")
            canvas.configure(bg=T["BG_INPUT"])
            canvas.create_rectangle(1, 1, max(w - 1, 2), h - 1, outline=T["BORDER_COLOR"])

            if is_arabic_text(text):
                counts = {}
                for ch in normalize_arabic(text):
                    if ch in ARABIC_INDEX:
                        counts[ch] = counts.get(ch, 0) + 1
                mode = "عربي (28)" if is_rtl else "Arabic (28)"
            else:
                counts = {}
                for ch in text.upper():
                    if ch in LATIN_INDEX:
                        counts[ch] = counts.get(ch, 0) + 1
                mode = "إنجليزي (26)" if is_rtl else "English (26)"

            total = sum(counts.values())
            if is_rtl:
                title = fix_bidi(f"\U0001f4ca {total} حرفًا · {len(counts)} مختلفًا · {mode}")
            else:
                title = f"\U0001f4ca {total} letters · {len(counts)} unique · {mode}"

            title_x = w - 14 if is_rtl else 14
            title_anchor = "e" if is_rtl else "w"
            canvas.create_text(
                title_x,
                h // 2,
                text=title,
                font=AppFonts.CAPTION_BOLD,
                fill=T["TEXT_LIGHT"],
                anchor=title_anchor,
            )

            if not counts:
                empty_x = 16 if is_rtl else w - 16
                empty_anchor = "w" if is_rtl else "e"
                canvas.create_text(
                    empty_x,
                    h // 2,
                    text=self._L("ابدأ بكتابة النص لعرض الإحصاءات…", "Start typing to view stats…"),
                    font=AppFonts.MICRO,
                    fill=T["TEXT_MUTED"],
                    anchor=empty_anchor,
                )
                return

            palette = (
                T["PRIMARY"],
                T["SECONDARY"],
                T["SUCCESS"],
                T["ACCENT"],
                T["PRIMARY_LIGHT"],
                T["INFO_LIGHT"],
                "#f472b6",
                "#34d399",
            )
            by_rank = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
            avail = max(80, w - 270)
            col_w = max(16, min(28, avail // len(by_rank)))
            max_cols = max(1, avail // col_w)
            by_rank = by_rank[:max_cols]
            max_count = by_rank[0][1]

            if is_rtl:
                x = 18
                for i, (ch, cnt) in enumerate(by_rank):
                    cx = x + col_w / 2
                    bar_h = max(3, int(round(cnt / max_count * 18)))
                    canvas.create_text(
                        cx, 12, text=ch, font=("Segoe UI", 10, "bold"), fill=T["TEXT_LIGHT"]
                    )
                    canvas.create_text(
                        cx, 25, text=str(cnt), font=("Segoe UI", 7), fill=T["TEXT_MUTED"]
                    )
                    canvas.create_rectangle(
                        x + 3, h - 6 - bar_h, x + col_w - 3, h - 6, fill=palette[i % len(palette)], outline=""
                    )
                    x += col_w
            else:
                x = w - 18
                for i, (ch, cnt) in enumerate(by_rank):
                    cx = x - col_w / 2
                    bar_h = max(3, int(round(cnt / max_count * 18)))
                    canvas.create_text(
                        cx, 12, text=ch, font=("Segoe UI", 10, "bold"), fill=T["TEXT_LIGHT"]
                    )
                    canvas.create_text(
                        cx, 25, text=str(cnt), font=("Segoe UI", 7), fill=T["TEXT_MUTED"]
                    )
                    canvas.create_rectangle(
                        x - col_w + 3, h - 6 - bar_h, x - 3, h - 6, fill=palette[i % len(palette)], outline=""
                    )
                    x -= col_w
        except Exception:
            pass
