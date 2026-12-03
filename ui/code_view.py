"""Code-explanation tab UI for CryptoEdu Pro (fast, zero-flicker rich-text rendering)."""

import bisect
import re

import customtkinter as ctk

from core.algorithms import CryptoCore
from core.textutils import fix_bidi
from ui.styles import AppFonts, AppSizes


class CodeViewMixin:
    def setup_code_tab(self):
        if getattr(self, "_code_built", False):
            self._update_code_labels()
            return
        T = self._T

        for widget in self.tab_code.winfo_children():
            widget.destroy()

        self._rendered_code_key = None
        self.tab_code.grid_columnconfigure(0, weight=1)
        self.tab_code.grid_columnconfigure(1, weight=1)
        self.tab_code.grid_rowconfigure(0, weight=1)

        # Left Pane: Source Code Viewer
        left_frame = ctk.CTkFrame(self.tab_code, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(14, 7), pady=14)
        left_frame.grid_rowconfigure(1, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)

        code_header = ctk.CTkFrame(
            left_frame,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        code_header.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self._code_header_frame = code_header

        code_header_content = ctk.CTkFrame(code_header, fg_color="transparent")
        code_header_content.pack(fill="x", padx=14, pady=10)

        dots = ctk.CTkFrame(code_header_content, fg_color="transparent")
        dots.pack(side="left")
        ctk.CTkLabel(dots, text="\u25cf", font=("Segoe UI", 9), text_color="#ef4444").pack(side="left", padx=2)
        ctk.CTkLabel(dots, text="\u25cf", font=("Segoe UI", 9), text_color="#f59e0b").pack(side="left", padx=2)
        ctk.CTkLabel(dots, text="\u25cf", font=("Segoe UI", 9), text_color="#10b981").pack(side="left", padx=2)

        self.code_title_label = ctk.CTkLabel(
            code_header_content,
            text="\U0001f4dd " + self.language_manager.current["code_full"],
            font=AppFonts.CARD_TITLE,
            text_color=T["TEXT_WHITE"],
        )
        self.code_title_label.pack(side="left", padx=12)

        self.copy_code_btn = ctk.CTkButton(
            code_header_content,
            text=self._L("\U0001f4cb نسخ الكود", "\U0001f4cb Copy Code"),
            width=110,
            height=30,
            font=AppFonts.CAPTION_BOLD,
            fg_color=T["BG_INPUT"],
            hover_color=T["PRIMARY"],
            text_color=T["TEXT_LIGHT"],
            border_width=1,
            border_color=T["BORDER_COLOR"],
            corner_radius=8,
            command=self.copy_code,
        )
        self.copy_code_btn.pack(side="right", padx=(10, 0))

        self._code_lang_badge = ctk.CTkLabel(
            code_header_content,
            text="Python",
            font=AppFonts.CODE_SMALL_BOLD,
            text_color=T["PRIMARY_LIGHT"],
        )
        self._code_lang_badge.pack(side="right")

        code_frame = ctk.CTkFrame(
            left_frame,
            fg_color=T.get("BG_CODE", "#10111a"),
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        code_frame.grid(row=1, column=0, sticky="nsew")
        code_frame.grid_rowconfigure(0, weight=1)
        code_frame.grid_columnconfigure(1, weight=1)
        self._code_container = code_frame

        self.line_numbers = ctk.CTkTextbox(
            code_frame,
            font=AppFonts.CODE,
            fg_color=T.get("BG_LINENUM", "#0b0c12"),
            text_color=T["TEXT_MUTED"],
            border_width=0,
            corner_radius=8,
            activate_scrollbars=False,
            state="disabled",
            width=52,
        )
        self.line_numbers.grid(row=0, column=0, sticky="ns", padx=(4, 0), pady=4)

        self.code_display = ctk.CTkTextbox(
            code_frame,
            font=AppFonts.CODE,
            fg_color=T.get("BG_CODE", "#10111a"),
            text_color=T["TEXT_LIGHT"],
            border_width=0,
            corner_radius=8,
            wrap="none",
        )
        self.code_display.grid(row=0, column=1, sticky="nsew", padx=(0, 4), pady=4)

        try:
            code_tb = self.code_display._textbox
            ln_tb = self.line_numbers._textbox
            orig_yscroll = code_tb.cget("yscrollcommand")

            def _sync_yscroll(*args):
                if orig_yscroll:
                    try:
                        self.code_display._y_scrollbar.set(*args)
                    except Exception:
                        pass
                try:
                    ln_tb.yview_moveto(args[0])
                except Exception:
                    pass

            code_tb.configure(yscrollcommand=_sync_yscroll)
        except Exception:
            pass

        # Right Pane: Fast Styled Rich-Text Line Explanations (zero 200-widget lag/flicker)
        right_frame = ctk.CTkFrame(self.tab_code, fg_color="transparent")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(7, 14), pady=14)
        right_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        expl_header = ctk.CTkFrame(
            right_frame,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        expl_header.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self._expl_header_frame = expl_header

        expl_header_content = ctk.CTkFrame(expl_header, fg_color="transparent")
        expl_header_content.pack(fill="x", padx=14, pady=10)

        self.expl_title_label = ctk.CTkLabel(
            expl_header_content,
            text="\U0001f4d6 " + self.language_manager.current["explanation"],
            font=AppFonts.CARD_TITLE,
            text_color=T["TEXT_WHITE"],
        )
        self.expl_title_label.pack(side="left")

        self.line_count_label = ctk.CTkLabel(
            expl_header_content,
            text="0 lines",
            font=AppFonts.CODE_SMALL,
            text_color=T["TEXT_MUTED"],
        )
        self.line_count_label.pack(side="right")

        self.expl_display = ctk.CTkTextbox(
            right_frame,
            font=AppFonts.BODY,
            fg_color=T["BG_INPUT"],
            text_color=T["TEXT_LIGHT"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
            wrap="word",
            state="disabled",
            padx=10,
            pady=10,
        )
        self.expl_display.grid(row=1, column=0, sticky="nsew")

        self.update_code_content()

    def _highlight_code(self, code_text):
        try:
            textbox = self.code_display._textbox
            textbox.configure(state="normal")
            textbox.delete("1.0", "end")
            textbox.insert("1.0", code_text)

            lines = code_text.split("\n")
            num_lines = len(lines)
            width = len(str(num_lines)) if num_lines > 0 else 1

            if not getattr(self, "_code_tags_configured", False):
                textbox.tag_configure("keyword", foreground="#c084fc")
                textbox.tag_configure("builtin", foreground="#22d3ee")
                textbox.tag_configure("funcdef", foreground="#fbbf24")
                textbox.tag_configure("docstring", foreground="#86efac")
                textbox.tag_configure("string", foreground="#34d399")
                textbox.tag_configure("number", foreground="#fb923c")
                textbox.tag_configure("comment", foreground="#64748b")
                textbox.tag_configure("operator", foreground="#f472b6")
                textbox.tag_configure("decorator", foreground="#e879f9")
                self._code_tags_configured = True

            cache = getattr(self, "_code_cache", None)
            if cache is None:
                cache = {}
                self._code_cache = cache

            cached_spans = cache.get(code_text)
            if cached_spans is None:
                line_starts = [0]
                for ln in lines[:-1]:
                    line_starts.append(line_starts[-1] + len(ln) + 1)

                def _lc(offset: int) -> str:
                    li = bisect.bisect_right(line_starts, offset) - 1
                    return f"{li + 1}.{offset - line_starts[li]}"

                patterns = (
                    ("comment", r"#[^\n]*"),
                    ("docstring", r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\''),
                    ("string", r'"[^"]*"|\'[^\']*\''),
                    (
                        "keyword",
                        r"\b(def|class|return|if|elif|else|for|while|import|from|try|except|raise|None|True|False|in|not|and|or|with|as|self|range|len|set|append|math|gcd)\b",
                    ),
                    (
                        "builtin",
                        r"\b(ord|chr|int|str|print|type|isinstance|replace|upper|lower|isalpha|isdigit|split|join|format|pow|zip|mod_inverse|caesar_encrypt|caesar_decrypt|affine_encrypt|affine_decrypt|vigenere_encrypt|vigenere_decrypt|playfair_encrypt|playfair_decrypt|playfair_matrix|hill_encrypt|hill_decrypt|hill_matrix)\b",
                    ),
                    ("funcdef", r"(?<=def\s)\w+"),
                    ("decorator", r"@\w+"),
                    ("number", r"\b\d+\b"),
                    ("operator", r"[+\-*/%=<>!&|^~]+"),
                )
                cached_spans = []
                for tag_name, pattern in patterns:
                    flat = []
                    for match in re.finditer(pattern, code_text):
                        flat.append(_lc(match.start()))
                        flat.append(_lc(match.end()))
                    if flat:
                        cached_spans.append((tag_name, tuple(flat)))
                cache[code_text] = cached_spans

            for tag_name, flat_indices in cached_spans:
                textbox.tag_add(tag_name, *flat_indices)

            textbox.configure(state="disabled")

            linenum_text = "\n".join(f"{i + 1:>{width}}" for i in range(num_lines))
            ln_box = self.line_numbers._textbox
            ln_box.configure(state="normal")
            ln_box.delete("1.0", "end")
            ln_box.insert("1.0", linenum_text)
            ln_box.configure(state="disabled")
        except Exception:
            try:
                textbox = self.code_display._textbox
                textbox.configure(state="normal")
                textbox.delete("1.0", "end")
                textbox.insert("1.0", code_text)
                textbox.configure(state="disabled")
            except Exception:
                pass

    def _render_explanations_fast(self, explanations):
        T = self._T
        is_rtl = self.language_manager.is_rtl
        tb = self.expl_display._textbox
        tb.configure(state="normal")
        tb.delete("1.0", "end")

        for tag in (
            "badge",
            "code_def",
            "code_accent",
            "code_line",
            "expl_ar",
            "expl_en",
            "divider",
            "ex_title_ar",
            "ex_title_en",
            "ex_body",
        ):
            try:
                tb.tag_delete(tag)
            except Exception:
                pass

        bg_card = T["BG_CARD"]
        bg_code = T.get("BG_CODE", T["BG_INPUT"])
        tb.tag_configure(
            "badge",
            foreground=T["PRIMARY_LIGHT"],
            background=T.get("PRIMARY_SUBTLE", bg_card),
            font=AppFonts.CODE_SMALL_BOLD,
            spacing1=8,
            lmargin1=6,
        )
        tb.tag_configure(
            "code_def",
            foreground=T["PRIMARY_LIGHT"],
            background=bg_code,
            font=AppFonts.CODE_BOLD,
            lmargin1=10,
            lmargin2=10,
            rmargin=10,
            spacing1=4,
            spacing3=4,
        )
        tb.tag_configure(
            "code_accent",
            foreground=T["ACCENT"],
            background=bg_code,
            font=AppFonts.CODE_SMALL_BOLD,
            lmargin1=10,
            lmargin2=10,
            rmargin=10,
            spacing1=4,
            spacing3=4,
        )
        tb.tag_configure(
            "code_line",
            foreground=T["SUCCESS_LIGHT"],
            background=bg_code,
            font=AppFonts.CODE_SMALL,
            lmargin1=10,
            lmargin2=10,
            rmargin=10,
            spacing1=4,
            spacing3=4,
        )
        tb.tag_configure(
            "expl_ar",
            foreground=T["TEXT_LIGHT"],
            background=bg_card,
            font=AppFonts.BODY,
            justify="right",
            lmargin1=12,
            lmargin2=12,
            rmargin=12,
            spacing1=4,
            spacing3=8,
        )
        tb.tag_configure(
            "expl_en",
            foreground=T["TEXT_LIGHT"],
            background=bg_card,
            font=AppFonts.BODY,
            justify="left",
            lmargin1=12,
            lmargin2=12,
            rmargin=12,
            spacing1=4,
            spacing3=8,
        )
        tb.tag_configure("divider", foreground=T["BORDER_COLOR"], font=("Segoe UI", 6), spacing1=2, spacing3=4)
        tb.tag_configure(
            "ex_title_ar",
            foreground=T["SUCCESS_LIGHT"],
            background=bg_card,
            font=AppFonts.CAPTION_BOLD,
            justify="right",
            lmargin1=12,
            rmargin=12,
            spacing1=10,
            spacing3=4,
        )
        tb.tag_configure(
            "ex_title_en",
            foreground=T["SUCCESS_LIGHT"],
            background=bg_card,
            font=AppFonts.CAPTION_BOLD,
            justify="left",
            lmargin1=12,
            rmargin=12,
            spacing1=10,
            spacing3=4,
        )
        tb.tag_configure(
            "ex_body",
            foreground=T["TEXT_WHITE"],
            background=bg_code,
            font=AppFonts.CODE_SMALL,
            justify="left",
            lmargin1=14,
            lmargin2=14,
            rmargin=14,
            spacing1=4,
            spacing3=8,
        )

        line_index = 0
        for code_snippet, expl_text in explanations:
            if not code_snippet.strip() and not expl_text.strip():
                continue
            line_index += 1
            if code_snippet.strip():
                tb.insert("end", f" {line_index:02d} ", "badge")
                tb.insert("end", " ")
                tag = (
                    "code_def"
                    if "def " in code_snippet
                    else "code_accent"
                    if "\U0001f539" in code_snippet
                    else "code_line"
                )
                tb.insert("end", f" {code_snippet.strip()} \n", tag)
            if expl_text.strip():
                is_ar = any("\u0600" <= c <= "\u06FF" for c in expl_text)
                display_text = fix_bidi(expl_text) if is_ar else expl_text
                tb.insert("end", f"{display_text}\n", "expl_ar" if (is_ar or is_rtl) else "expl_en")
            tb.insert("end", "\n", "divider")

        examples = {
            "Caesar": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "caesar_encrypt('HELLO WORLD', key=3)  \u2794  'KHOOR ZRUOG'\ncaesar_decrypt('KHOOR ZRUOG', key=3)  \u2794  'HELLO WORLD'",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "caesar_encrypt('HELLO WORLD', key=3)  \u2794  'KHOOR ZRUOG'\ncaesar_decrypt('KHOOR ZRUOG', key=3)  \u2794  'HELLO WORLD'",
                ),
            },
            "Affine": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "affine_encrypt('HELLO', m=7, k=10)   \u2794  'ZEBBO'\naffine_decrypt('ZEBBO', m=7, k=10)   \u2794  'HELLO'",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "affine_encrypt('HELLO', m=7, k=10)   \u2794  'ZEBBO'\naffine_decrypt('ZEBBO', m=7, k=10)   \u2794  'HELLO'",
                ),
            },
            "Vigenere": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "vigenere_encrypt('ATTACKATDAWN', key='LEMON')  \u2794  'LXFOPVEFRNHR'\nvigenere_decrypt('LXFOPVEFRNHR', key='LEMON')  \u2794  'ATTACKATDAWN'",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "vigenere_encrypt('ATTACKATDAWN', key='LEMON')  \u2794  'LXFOPVEFRNHR'\nvigenere_decrypt('LXFOPVEFRNHR', key='LEMON')  \u2794  'ATTACKATDAWN'",
                ),
            },
            "Playfair": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "playfair_encrypt('INSTRUMENT', key='MONARCHY') \u2794 'GATLMZCLRQ'\nplayfair_decrypt('GATLMZCLRQ', key='MONARCHY') \u2794 'INSTRUMENT'",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "playfair_encrypt('INSTRUMENT', key='MONARCHY') \u2794 'GATLMZCLRQ'\nplayfair_decrypt('GATLMZCLRQ', key='MONARCHY') \u2794 'INSTRUMENT'",
                ),
            },
            "Hill": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "hill_encrypt('HI', key='HILL')  \u2794  'JJ'  (Matrix: [[7,8],[11,11]])\nhill_decrypt('JJ', key='HILL')  \u2794  'HI'",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "hill_encrypt('HI', key='HILL')  \u2794  'JJ'  (Matrix: [[7,8],[11,11]])\nhill_decrypt('JJ', key='HILL')  \u2794  'HI'",
                ),
            },
            "DiffieHellman": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "Public: p=23, g=5 | KAIDO (a=6) \u2794 A=8 | ALEX (b=15) \u2794 B=19\nShared Secret: s_kaido = 19^6 mod 23 = 2 | s_alex = 8^15 mod 23 = 2",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "Public: p=23, g=5 | KAIDO (a=6) \u2794 A=8 | ALEX (b=15) \u2794 B=19\nShared Secret: s_kaido = 19^6 mod 23 = 2 | s_alex = 8^15 mod 23 = 2",
                ),
            },
            "RSA": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "Keys: p=61, q=53, e=17 \u2794 n=3233, \u03c6(n)=3120, d=2753\nrsa_encrypt('HI', 61, 53, 17)  \u2794  [3000, 1486]\nrsa_decrypt([3000, 1486], 61, 53, 17)  \u2794  'HI'",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "Keys: p=61, q=53, e=17 \u2794 n=3233, \u03c6(n)=3120, d=2753\nrsa_encrypt('HI', 61, 53, 17)  \u2794  [3000, 1486]\nrsa_decrypt([3000, 1486], 61, 53, 17)  \u2794  'HI'",
                ),
            },
            "SDES": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "sdes_encrypt('10101101', key='1010110011')  \u2794  '00111100'\nsdes_decrypt('00111100', key='1010110011')  \u2794  '10101101'",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "sdes_encrypt('10101101', key='1010110011')  \u2794  '00111100'\nsdes_decrypt('00111100', key='1010110011')  \u2794  '10101101'",
                ),
            },
            "DES": {
                "AR": (
                    "\u25b6\ufe0f مخرجات تشغيل تجريبية (Run Output)",
                    "des_encrypt('0000000100100011...', key='0001001100110100...')\n  \u2794  '1000010111101000...'  (Hex: 85E813540F0AB405)",
                ),
                "EN": (
                    "\u25b6\ufe0f Execution Output Example",
                    "des_encrypt('0000000100100011...', key='0001001100110100...')\n  \u2794  '1000010111101000...'  (Hex: 85E813540F0AB405)",
                ),
            },
        }
        if self.current_cipher in examples:
            ex_title, ex_body = examples[self.current_cipher].get(self.lang, examples[self.current_cipher]["EN"])
            is_title_ar = any("\u0600" <= c <= "\u06FF" for c in ex_title)
            tb.insert(
                "end",
                f"{fix_bidi(ex_title) if is_title_ar else ex_title}\n",
                "ex_title_ar" if is_title_ar else "ex_title_en",
            )
            tb.insert("end", f"{ex_body}\n", "ex_body")

        tb.configure(state="disabled")
        tb.yview_moveto(0.0)
        return line_index

    def update_code_content(self):
        try:
            if not hasattr(self, "code_display") or not hasattr(self, "expl_display"):
                return

            key = (self.current_cipher, self.lang, self.current_theme_name)
            if getattr(self, "_rendered_code_key", None) == key:
                return

            if getattr(self, "_code_highlight_after", None):
                try:
                    self.after_cancel(self._code_highlight_after)
                except Exception:
                    pass
                self._code_highlight_after = None

            full_code = CryptoCore.get_full_code(self.current_cipher)
            self._highlight_code(full_code)

            explanations = CryptoCore.get_explanation(self.current_cipher, self.lang)
            line_index = self._render_explanations_fast(explanations)

            if hasattr(self, "line_count_label"):
                unit = self._L("خطوة", "steps")
                self.line_count_label.configure(text=self._fb(f"{line_index} {unit}") if self.lang == "AR" else f"{line_index} {unit}")

            self._rendered_code_key = key

        except Exception as e:
            if hasattr(self, "code_display"):
                try:
                    self.code_display.configure(state="normal")
                    self.code_display.delete("1.0", "end")
                    self.code_display.insert("1.0", f"\u274c Error: {fix_bidi(str(e))}")
                    self.code_display.configure(state="disabled")
                except Exception:
                    pass
