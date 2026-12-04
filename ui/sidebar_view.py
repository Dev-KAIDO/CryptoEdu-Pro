"""Sidebar construction, GlassDropdowns, RTL/LTR alignment, and theme refresh."""

import customtkinter as ctk

from core.registry import algorithm_names, get_algorithm
from ui.app_icon import load_brand_ctk_image
from ui.styles import AppFonts, AppSizes
from ui.theme_manager import THEME_DEFINITIONS
from ui.widgets import GlassDropdown


class SidebarViewMixin:
    def _theme_badges(self):
        return {
            name: ("\u25cf", THEME_DEFINITIONS[name]["PRIMARY"])
            for name in self.THEME_NAMES
            if name in THEME_DEFINITIONS
        }

    def _cipher_badges(self):
        T = self._T
        cat_meta = {
            "classical": ("\U0001f3db", T["PRIMARY_LIGHT"]),
            "public_key": ("\U0001f511", T["ACCENT"]),
            "block": ("\U0001f9f1", T["SECONDARY"]),
        }
        return {
            self._cipher_display(name): cat_meta.get(get_algorithm(name).category, ("\U0001f510", T["PRIMARY_LIGHT"]))
            for name in algorithm_names()
        }

    def setup_sidebar(self):
        T = self._T
        is_rtl = self.language_manager.is_rtl
        anchor = "e" if is_rtl else "w"

        self.sidebar = ctk.CTkFrame(
            self,
            width=AppSizes.SIDEBAR_WIDTH,
            corner_radius=0,
            fg_color=T["BG_SIDEBAR"],
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(1, weight=1)
        self.sidebar.grid_columnconfigure(0, weight=1)

        # Top brand header (fixed)
        brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 6))

        logo_row = ctk.CTkFrame(brand_frame, fg_color="transparent")
        logo_row.pack(fill="x")

        brand_img = load_brand_ctk_image((44, 44))
        self._brand_has_image = brand_img is not None
        self.icon_bg = ctk.CTkFrame(
            logo_row,
            fg_color="transparent" if self._brand_has_image else T["PRIMARY"],
            corner_radius=12,
            width=46,
            height=46,
        )
        self.icon_bg.pack(side="left")
        self.icon_bg.pack_propagate(False)
        if brand_img is not None:
            ctk.CTkLabel(self.icon_bg, text="", image=brand_img).pack(expand=True)
        else:
            ctk.CTkLabel(self.icon_bg, text="\U0001f510", font=("Segoe UI", 22)).pack(expand=True)

        title_col = ctk.CTkFrame(logo_row, fg_color="transparent")
        title_col.pack(side="left", padx=(10, 0), fill="x", expand=True)

        self.logo = ctk.CTkLabel(
            title_col,
            text="CryptoEdu Pro",
            font=("Segoe UI", 19, "bold"),
            text_color=T["TEXT_WHITE"],
            anchor="w",
        )
        self.logo.pack(fill="x")

        self.author_card = ctk.CTkFrame(
            brand_frame,
            fg_color=T["BG_CARD"],
            corner_radius=8,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self.author_card.pack(pady=(8, 2), fill="x")
        self.author = ctk.CTkLabel(
            self.author_card,
            text=self._fb(self.language_manager.current["author"]),
            font=AppFonts.CAPTION_BOLD,
            text_color=T["PRIMARY_LIGHT"],
        )
        self.author.pack(padx=10, pady=6)

        # Scrollable sidebar body (single scroll container, zero nested scrollables)
        self._sidebar_scroll = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            scrollbar_button_color=T["BORDER_COLOR"],
            scrollbar_button_hover_color=T["PRIMARY"],
        )
        self._sidebar_scroll.grid(row=1, column=0, sticky="nsew", padx=(8, 2), pady=(0, 8))

        body = self._sidebar_scroll
        self._sidebar_dividers = []

        def _divider():
            d = ctk.CTkFrame(body, height=1, fg_color=T["BORDER_COLOR"])
            d.pack(fill="x", padx=12, pady=5)
            self._sidebar_dividers.append(d)

        _divider()

        # Language selector
        lang_section = ctk.CTkFrame(body, fg_color="transparent")
        lang_section.pack(pady=2, padx=12, fill="x")

        self._sidebar_lang_label = ctk.CTkLabel(
            lang_section,
            text="\U0001f310 " + self.language_manager.current["language"],
            font=AppFonts.CAPTION_BOLD,
            text_color=T["TEXT_GRAY"],
            anchor=anchor,
        )
        self._sidebar_lang_label.pack(fill="x", pady=(0, 6))

        self.lang_btn = ctk.CTkSegmentedButton(
            lang_section,
            values=["AR", "EN"],
            command=self.change_language,
            font=AppFonts.BUTTON_SMALL,
            selected_color=T["PRIMARY"],
            selected_hover_color=T["PRIMARY_LIGHT"],
            unselected_color=T["BG_CARD"],
            unselected_hover_color=T["BG_CARD_HOVER"],
            text_color=T["TEXT_WHITE"],
            height=36,
        )
        self.lang_btn.set(self.lang)
        self.lang_btn.pack(fill="x")

        # Theme selector (Frosted Glass Dropdown)
        theme_section = ctk.CTkFrame(body, fg_color="transparent")
        theme_section.pack(pady=(6, 2), padx=12, fill="x")

        self._sidebar_theme_label = ctk.CTkLabel(
            theme_section,
            text="\U0001f3a8 " + self.language_manager.current.get("theme", self._L("المظهر", "Theme")),
            font=AppFonts.CAPTION_BOLD,
            text_color=T["TEXT_GRAY"],
            anchor=anchor,
        )
        self._sidebar_theme_label.pack(fill="x", pady=(0, 6))

        self.theme_menu = GlassDropdown(
            theme_section,
            values=list(self.THEME_NAMES),
            command=self.change_theme,
            theme=T,
            is_rtl=is_rtl,
            item_badges=self._theme_badges(),
            height=38,
        )
        self.theme_menu.set(self.current_theme_name)
        self.theme_menu.pack(fill="x")

        _divider()

        # Cipher selector (Frosted Glass Dropdown) & quick search
        cipher_section = ctk.CTkFrame(body, fg_color="transparent")
        cipher_section.pack(pady=2, padx=12, fill="x")

        self._sidebar_cipher_label = ctk.CTkLabel(
            cipher_section,
            text="\u2699\ufe0f " + self.language_manager.current["select_cipher"],
            font=AppFonts.CAPTION_BOLD,
            text_color=T["TEXT_GRAY"],
            anchor=anchor,
        )
        self._sidebar_cipher_label.pack(fill="x", pady=(0, 6))

        self.cipher_menu = GlassDropdown(
            cipher_section,
            values=[self._cipher_display(name) for name in algorithm_names()],
            command=self._on_cipher_menu_choice,
            theme=T,
            is_rtl=is_rtl,
            item_badges=self._cipher_badges(),
            height=38,
        )
        self.cipher_menu.set(self._cipher_display(self.current_cipher))
        self.cipher_menu.pack(fill="x")

        self.cipher_search = ctk.CTkEntry(
            cipher_section,
            placeholder_text=self._L("\U0001f50e اكتب للبحث عن شفرة…", "\U0001f50e Type to search a cipher…"),
            font=AppFonts.CAPTION,
            fg_color=T["BG_INPUT"],
            text_color=T["TEXT_WHITE"],
            border_color=T["BORDER_COLOR"],
            border_width=1,
            height=32,
        )
        self.cipher_search.pack(fill="x", pady=(8, 2))
        self.cipher_search.bind("<KeyRelease>", self._filter_cipher_results)
        self.cipher_search_results = ctk.CTkFrame(cipher_section, fg_color="transparent")

        self.cipher_info_card = ctk.CTkFrame(
            body,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self.cipher_info_card.pack(pady=(6, 4), padx=12, fill="x")

        desc_txt = self.language_manager.current[f"desc_{self.current_cipher.lower()}"]
        self.cipher_info_label = ctk.CTkLabel(
            self.cipher_info_card,
            text=self._fb(desc_txt),
            font=AppFonts.CAPTION,
            text_color=T["TEXT_LIGHT"],
            wraplength=172,
            justify="right" if is_rtl else "left",
            anchor=anchor,
        )
        self.cipher_info_label.pack(fill="x", padx=12, pady=7)

        # Actions, operations counter, history, help
        stats_frame = ctk.CTkFrame(body, fg_color="transparent")
        stats_frame.pack(pady=4, padx=12, fill="x")

        self.operations_card = ctk.CTkFrame(
            stats_frame,
            fg_color=T["BG_CARD"],
            corner_radius=8,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self.operations_card.pack(fill="x", pady=(2, 6))

        self._ops_icon_label = ctk.CTkLabel(self.operations_card, text="\U0001f4ca", font=AppFonts.BODY)
        self.ops_label = ctk.CTkLabel(
            self.operations_card,
            text=self._ops_label_text(),
            font=AppFonts.CAPTION_BOLD,
            text_color=T["TEXT_LIGHT"],
        )
        self._layout_ops_card()

        self.quick_test_btn = ctk.CTkButton(
            stats_frame,
            text="\U0001f9ea " + self.language_manager.current["quick_test"],
            command=self._quick_test,
            font=AppFonts.BUTTON_SMALL,
            fg_color=T["PRIMARY"],
            hover_color=T["PRIMARY_LIGHT"],
            text_color="#ffffff",
            corner_radius=8,
            height=AppSizes.BUTTON_HEIGHT_SMALL,
        )
        self.quick_test_btn.pack(fill="x", pady=4)

        self.history_frame = ctk.CTkFrame(
            stats_frame,
            fg_color=T["BG_CARD"],
            corner_radius=8,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self.history_frame.pack(fill="x", pady=6)

        history_header = ctk.CTkFrame(self.history_frame, fg_color="transparent")
        history_header.pack(fill="x", padx=10, pady=(8, 4))
        self._sidebar_history_label = ctk.CTkLabel(
            history_header,
            text="\U0001f4cb " + self.language_manager.current["history"],
            font=AppFonts.CAPTION_BOLD,
            text_color=T["TEXT_LIGHT"],
        )
        self.history_clear_btn = ctk.CTkButton(
            history_header,
            text="\U0001f5d1\ufe0f",
            width=26,
            height=24,
            font=AppFonts.MICRO,
            fg_color="transparent",
            hover_color=T["ERROR"],
            text_color=T["TEXT_GRAY"],
            command=self._clear_history,
        )
        self._layout_history_header()

        # Non-nested plain frame inside _sidebar_scroll (removes nested scrollable lag)
        self.history_list_frame = ctk.CTkFrame(
            self.history_frame, fg_color=T["BG_INPUT"], corner_radius=6
        )
        self.history_list_frame.pack(fill="x", padx=8, pady=(0, 8))

        self.history_items = []
        self._refresh_history()

        self.help_btn = ctk.CTkButton(
            stats_frame,
            text="\u2753 " + self.language_manager.current["help"],
            command=self._show_help,
            font=AppFonts.BUTTON_SMALL,
            fg_color=T["BG_CARD"],
            hover_color=T["BG_CARD_HOVER"],
            text_color=T["ACCENT"],
            border_width=1,
            border_color=T["BORDER_COLOR"],
            corner_radius=8,
            height=AppSizes.BUTTON_HEIGHT_SMALL,
        )
        self.help_btn.pack(fill="x", pady=(2, 8))

    def _layout_ops_card(self):
        if not hasattr(self, "_ops_icon_label") or not hasattr(self, "ops_label"):
            return
        self._ops_icon_label.pack_forget()
        self.ops_label.pack_forget()
        side = "right" if self.language_manager.is_rtl else "left"
        self._ops_icon_label.pack(side=side, padx=(8, 6) if side == "right" else (10, 6), pady=7)
        self.ops_label.pack(side=side, pady=7)

    def _layout_history_header(self):
        if not hasattr(self, "_sidebar_history_label") or not hasattr(self, "history_clear_btn"):
            return
        self._sidebar_history_label.pack_forget()
        self.history_clear_btn.pack_forget()
        if self.language_manager.is_rtl:
            self._sidebar_history_label.pack(side="right")
            self.history_clear_btn.pack(side="left")
        else:
            self._sidebar_history_label.pack(side="left")
            self.history_clear_btn.pack(side="right")

    def _cipher_display(self, name):
        try:
            return self.language_manager.current.get(name.lower(), name)
        except Exception:
            return name

    def _ops_label_text(self):
        ops_text = self.language_manager.current["operations"]
        count = getattr(self, "operations_count", 0)
        return f"{count} {ops_text}"

    def _on_cipher_menu_choice(self, display_name):
        self.change_cipher(self._cipher_canonical(display_name))

    def _cipher_canonical(self, display_name):
        for name in algorithm_names():
            if self._cipher_display(name) == display_name:
                return name
        return display_name

    def _refresh_cipher_menu(self):
        if not hasattr(self, "cipher_menu"):
            return
        try:
            self.cipher_menu.configure(
                values=[self._cipher_display(n) for n in algorithm_names()],
                item_badges=self._cipher_badges(),
                is_rtl=self.language_manager.is_rtl,
            )
            self.cipher_menu.set(self._cipher_display(self.current_cipher))
        except Exception:
            pass

    def _refresh_sidebar_texts(self):
        """Refresh all sidebar labels, alignment, and buttons upon language change."""
        try:
            current = self.language_manager.current
            is_rtl = self.language_manager.is_rtl
            anchor = "e" if is_rtl else "w"

            if hasattr(self, "author"):
                self.author.configure(text=self._fb(current["author"]))
            if hasattr(self, "_sidebar_lang_label"):
                self._sidebar_lang_label.configure(
                    text="\U0001f310 " + current["language"], anchor=anchor
                )
            if hasattr(self, "_sidebar_theme_label"):
                self._sidebar_theme_label.configure(
                    text="\U0001f3a8 " + current.get("theme", self._L("المظهر", "Theme")),
                    anchor=anchor,
                )
            if hasattr(self, "theme_menu"):
                self.theme_menu.set_rtl(is_rtl)
            if hasattr(self, "_sidebar_cipher_label"):
                self._sidebar_cipher_label.configure(
                    text="\u2699\ufe0f " + current["select_cipher"], anchor=anchor
                )
            if hasattr(self, "cipher_search"):
                self.cipher_search.configure(
                    placeholder_text=self._L("\U0001f50e اكتب للبحث عن شفرة…", "\U0001f50e Type to search a cipher…")
                )
            if hasattr(self, "cipher_info_label"):
                desc_txt = current[f"desc_{self.current_cipher.lower()}"]
                self.cipher_info_label.configure(
                    text=self._fb(desc_txt),
                    justify="right" if is_rtl else "left",
                    anchor=anchor,
                )
            if hasattr(self, "ops_label"):
                self.ops_label.configure(text=self._ops_label_text())
            if hasattr(self, "quick_test_btn"):
                self.quick_test_btn.configure(text="\U0001f9ea " + current["quick_test"])
            if hasattr(self, "help_btn"):
                self.help_btn.configure(text="\u2753 " + current["help"])
            if hasattr(self, "_sidebar_history_label"):
                self._sidebar_history_label.configure(text="\U0001f4cb " + current["history"])

            self._layout_ops_card()
            self._layout_history_header()
            self._refresh_history()
            self._refresh_cipher_menu()
        except Exception:
            pass

    def _filter_cipher_results(self, event=None):
        try:
            query = self.cipher_search.get().strip().lower()
        except Exception:
            return
        frame = self.cipher_search_results
        for w in frame.winfo_children():
            w.destroy()
        if not query:
            frame.pack_forget()
            return
        matches = []
        for name in algorithm_names():
            if query in name.lower():
                matches.append(name)
                continue
            display = self.language_manager.current.get(name.lower())
            if display and query in str(display).lower():
                matches.append(name)
        if event is not None and getattr(event, "keysym", "") == "Return" and matches:
            self._select_searched_cipher(matches[0])
            return
        if not matches:
            frame.pack_forget()
            return
        T = self._T
        frame.pack(fill="x", pady=(2, 4))
        max_results = 7
        for name in matches[:max_results]:
            display = self.language_manager.current.get(name.lower(), name)
            ctk.CTkButton(
                frame,
                text="\U0001f510 " + display,
                anchor="e" if self.language_manager.is_rtl else "w",
                height=28,
                font=AppFonts.CAPTION,
                fg_color=T["BG_CARD"],
                hover_color=T["BG_CARD_HOVER"],
                text_color=T["TEXT_LIGHT"],
                corner_radius=8,
                command=lambda n=name: self._select_searched_cipher(n),
            ).pack(fill="x", pady=1)
        if len(matches) > max_results:
            ctk.CTkLabel(
                frame,
                text=self._L(
                    f"… و{len(matches) - max_results} نتيجة إضافية",
                    f"… and {len(matches) - max_results} more",
                ),
                font=AppFonts.MICRO,
                text_color=T["TEXT_MUTED"],
            ).pack()

    def _select_searched_cipher(self, name):
        try:
            self.cipher_search.delete(0, "end")
            self.cipher_search_results.pack_forget()
            for w in self.cipher_search_results.winfo_children():
                w.destroy()
        except Exception:
            pass
        if hasattr(self, "cipher_menu"):
            self.cipher_menu.set(self._cipher_display(name))
        self.change_cipher(name)
