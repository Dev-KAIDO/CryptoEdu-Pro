"""Interactive step-by-step Cryptography Analysis Studio for CryptoEdu Pro.

Consumes verified :class:`core.analyzer.AnalysisReport` traces produced by
:class:`core.analyzer.CryptoAnalyzer` and presents them with:
- Structured logical sections (Operation Info, Text Comparison, Visual Stage,
  Step Formula & Explanation, Intermediate Result, Interactive Step Timeline)
- Algorithm-specific visual diagrams (Caesar wheel, Affine ring, Vigenere
  aligned strip, Playfair matrix, Hill 2x2 vector math, Diffie-Hellman channel,
  RSA modular power lock, S-DES & DES Feistel round block diagrams)
- Non-blocking playback controls (Reset, Prev, Play/Pause, Next, End, Speed)
  with purposeful canvas transitions via ``after()`` scheduling.
"""

import math
import tkinter as tk

import customtkinter as ctk

from core.analyzer import AnalysisReport, AnalysisStep, CryptoAnalyzer
from ui.styles import AppFonts, AppSizes


class AnalysisViewMixin:
    # ------------------------------------------------------------------
    # Entry bar & full-page container
    # ------------------------------------------------------------------
    def _build_analysis_section(self):
        """Compact 'Analysis Ready' chip beside the cipher title."""
        T = self._T
        bar = ctk.CTkFrame(
            self._header_frame,
            fg_color=T["BG_CARD"],
            corner_radius=12,
            border_width=1,
            border_color=T["PRIMARY"],
        )
        self._analysis_bar_label = ctk.CTkLabel(
            bar,
            text=self._L("\U0001f50d  تحليل التشفير جاهز", "\U0001f50d  Analysis Ready"),
            font=AppFonts.CAPTION_BOLD,
            text_color=T["PRIMARY_LIGHT"],
        )
        self.analysis_btn_bar = ctk.CTkButton(
            bar,
            text=self._L("عرض التحليل", "Open"),
            font=AppFonts.BUTTON_SMALL,
            fg_color=T["PRIMARY"],
            hover_color=T["PRIMARY_LIGHT"],
            text_color="#ffffff",
            corner_radius=8,
            height=32,
            width=92,
            command=self._show_analysis,
        )
        self._analysis_bar = bar
        self._layout_analysis_bar()
        bar.pack_forget()
        self._analysis_ready = False

    def _layout_analysis_bar(self):
        bar = getattr(self, "_analysis_bar", None)
        if bar is None:
            return
        self._analysis_bar_label.pack_forget()
        self.analysis_btn_bar.pack_forget()
        if self.language_manager.is_rtl:
            self._analysis_bar_label.pack(side="right", padx=(10, 8), pady=6)
            self.analysis_btn_bar.pack(side="left", padx=(8, 4), pady=6)
        else:
            self._analysis_bar_label.pack(side="left", padx=(10, 8), pady=6)
            self.analysis_btn_bar.pack(side="right", padx=(4, 8), pady=6)

    def _build_analysis_page(self):
        """Full-window overlay page hosting the interactive Code Analysis studio."""
        T = self._T
        page = ctk.CTkFrame(self, fg_color=T["BG_DARK"], corner_radius=0)
        page.grid(row=0, column=0, columnspan=2, rowspan=2, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        page.grid_remove()

        header = ctk.CTkFrame(page, fg_color=T["BG_CARD"], corner_radius=0, height=60)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)
        header.grid_propagate(False)
        self._analysis_header = header

        self._analysis_header_border = ctk.CTkFrame(
            page, height=1, fg_color=T["BORDER_COLOR"], corner_radius=0
        )

        self.analysis_page_back = ctk.CTkButton(
            header,
            text="",
            font=AppFonts.BUTTON_SMALL,
            fg_color=T["SECONDARY"],
            hover_color=T["PRIMARY_LIGHT"],
            text_color="#082f49",
            corner_radius=9,
            height=36,
            width=165,
            command=self._close_analysis_page,
        )
        self.analysis_page_title = ctk.CTkLabel(
            header,
            text="",
            font=AppFonts.SECTION_TITLE,
            text_color=T["PRIMARY_LIGHT"],
        )
        self._analysis_op_badge = ctk.CTkLabel(
            header,
            text="",
            font=AppFonts.CAPTION_BOLD,
            fg_color=T.get("PRIMARY_SUBTLE", T["BG_INPUT"]),
            text_color=T["TEXT_WHITE"],
            corner_radius=8,
            padx=12,
            pady=4,
        )

        self.analysis_scroll = ctk.CTkFrame(page, fg_color="transparent", corner_radius=0)
        self.analysis_scroll.grid(row=1, column=0, sticky="nsew")
        self.analysis_scroll.grid_columnconfigure(0, weight=1)
        self.analysis_scroll.grid_rowconfigure(0, weight=1)

        self.analysis_content = ctk.CTkFrame(self.analysis_scroll, fg_color="transparent", corner_radius=0)
        self.analysis_content.grid(row=0, column=0, sticky="nsew", padx=20, pady=(12, 16))
        self.analysis_content.grid_columnconfigure(0, weight=1)

        self.analysis_page = page
        self._analysis_report: AnalysisReport | None = None
        self._analysis_step_idx = 0
        self._analysis_playing = False
        self._analysis_speed_ms = 1400
        self._analysis_play_after = None
        self._analysis_anim_after = None
        self._analysis_ui_dirty = False
        self._analysis_error = None
        self._studio_built = False
        self._studio_theme_key = None
        self._last_stage_size = None
        self._last_summary_size = None
        self._timeline_hits = []
        self._timeline_scroll_x = 0
        self._last_analysis_args = None
        self._layout_analysis_header()

    def _layout_analysis_header(self):
        if not hasattr(self, "analysis_page_back"):
            return
        is_rtl = self.language_manager.is_rtl
        self.analysis_page_back.grid_forget()
        self.analysis_page_title.grid_forget()
        self._analysis_op_badge.grid_forget()

        self.analysis_page_back.configure(
            text=("\u2192  " if is_rtl else "\u2190  ") + self._L("العودة إلى التشفير", "Back to Encryption")
        )
        cipher = getattr(self, "current_cipher", "Caesar")
        self.analysis_page_title.configure(
            text="\U0001f50d  " + self._L("تحليل التشفير التفاعلي", "Interactive Code Analysis") + f" — {cipher}"
        )

        if is_rtl:
            self._analysis_op_badge.grid(row=0, column=0, sticky="w", padx=(20, 8), pady=12)
            self.analysis_page_title.grid(row=0, column=1, sticky="e", padx=12)
            self.analysis_page_back.grid(row=0, column=2, sticky="e", padx=(8, 20), pady=12)
        else:
            self.analysis_page_back.grid(row=0, column=0, sticky="w", padx=(20, 8), pady=12)
            self.analysis_page_title.grid(row=0, column=1, sticky="w", padx=12)
            self._analysis_op_badge.grid(row=0, column=2, sticky="e", padx=(8, 20), pady=12)

    # ------------------------------------------------------------------
    # Lifecycle, scheduling & keyboard shortcuts
    # ------------------------------------------------------------------
    def _open_analysis_page(self):
        if not getattr(self, "_analysis_ready", False):
            self.status_bar.set_status(
                "\u26a0\ufe0f "
                + self._L("قم بعملية تشفير أو فك تشفير أولاً!", "Run an encrypt or decrypt operation first!"),
                self._T["WARNING"],
            )
            return
        self._layout_analysis_header()
        if getattr(self, "_analysis_ui_dirty", False):
            self._render_analysis_studio_from_state()
        self.analysis_page.grid()
        self.analysis_page.tkraise()
        self._bind_analysis_keys(True)

    def _close_analysis_page(self):
        self._stop_analysis_timers()
        self._bind_analysis_keys(False)
        if hasattr(self, "analysis_page"):
            self.analysis_page.grid_remove()
        if hasattr(self, "_output_card"):
            try:
                self._output_card.update_idletasks()
            except Exception:
                pass

    def _bind_analysis_keys(self, bind: bool):
        try:
            if bind:
                self.bind("<Left>", self._on_analysis_key_left)
                self.bind("<Right>", self._on_analysis_key_right)
                self.bind("<space>", self._on_analysis_key_space)
                self.bind("<Escape>", lambda e: self._close_analysis_page())
            else:
                for seq in ("<Left>", "<Right>", "<space>", "<Escape>"):
                    self.unbind(seq)
        except Exception:
            pass

    def _on_analysis_key_left(self, _event=None):
        if not self.analysis_page.winfo_ismapped():
            return
        if self.language_manager.is_rtl:
            self._analysis_next_step()
        else:
            self._analysis_prev_step()

    def _on_analysis_key_right(self, _event=None):
        if not self.analysis_page.winfo_ismapped():
            return
        if self.language_manager.is_rtl:
            self._analysis_prev_step()
        else:
            self._analysis_next_step()

    def _on_analysis_key_space(self, _event=None):
        if self.analysis_page.winfo_ismapped():
            self._analysis_toggle_play()
            return "break"

    def _scroll_analysis_page(self):
        pass

    def _show_analysis(self):
        self._open_analysis_page()

    def _stop_analysis_timers(self):
        self._analysis_playing = False
        for attr in ("_analysis_play_after", "_analysis_anim_after"):
            job = getattr(self, attr, None)
            if job:
                try:
                    self.after_cancel(job)
                except Exception:
                    pass
                setattr(self, attr, None)
        if hasattr(self, "_an_play_btn"):
            try:
                self._an_play_btn.configure(text="\u25b6 " + self._L("تشغيل", "Play"))
            except Exception:
                pass

    def _cancel_deferred_analysis(self):
        dn = getattr(self, "_analysis_defer_after", None)
        if dn:
            try:
                self.after_cancel(dn)
            except Exception:
                pass
            self._analysis_defer_after = None
        self._stop_analysis_timers()

    def _reset_analysis_state(self):
        self._analysis_ready = False
        self._analysis_report = None
        self._analysis_error = None
        self._analysis_ui_dirty = False
        self._last_analysis_args = None
        self._last_stage_size = None
        self._last_summary_size = None
        self._timeline_hits = []
        self._cancel_deferred_analysis()
        self._close_analysis_page()
        try:
            self._analysis_bar.pack_forget()
        except Exception:
            pass
        for attr in ("_summary_canvas", "_stage_canvas", "_timeline_canvas"):
            cv = getattr(self, attr, None)
            if cv is not None:
                try:
                    cv.delete("all")
                except Exception:
                    pass

    def _schedule_analysis(self, text, result, operation, keys=None):
        self._cancel_deferred_analysis()
        if keys is None:
            keys = self.get_key_values()
        snapshot_keys = tuple(str(k) for k in keys)
        self._last_analysis_args = (self.current_cipher, text, snapshot_keys, operation)
        self._analysis_defer_after = self.after(
            15, lambda: self._update_analysis(text, result, operation, snapshot_keys)
        )

    def _refresh_analysis_language(self):
        self._layout_analysis_header()
        if getattr(self, "_analysis_ready", False) and self._last_analysis_args is not None:
            cipher, text, keys, op = self._last_analysis_args
            if cipher == self.current_cipher:
                cur_step = getattr(self, "_analysis_step_idx", 0)
                self._update_analysis(text, "", op, keys, preserve_step=cur_step)

    def _apply_theme_analysis_page(self):
        T = self._T
        try:
            self.analysis_page.configure(fg_color=T["BG_DARK"])
            self._analysis_header.configure(fg_color=T["BG_CARD"])
            self._analysis_header_border.configure(fg_color=T["BORDER_COLOR"])
            self.analysis_page_title.configure(text_color=T["PRIMARY_LIGHT"])
            self.analysis_page_back.configure(fg_color=T["SECONDARY"], hover_color=T["PRIMARY_LIGHT"])
            self._analysis_op_badge.configure(
                fg_color=T.get("PRIMARY_SUBTLE", T["BG_INPUT"]), text_color=T["TEXT_WHITE"]
            )
            self._analysis_bar.configure(fg_color=T["BG_CARD"], border_color=T["PRIMARY"])
            self._analysis_bar_label.configure(text_color=T["PRIMARY_LIGHT"])
            self.analysis_btn_bar.configure(fg_color=T["PRIMARY"], hover_color=T["PRIMARY_LIGHT"])
        except Exception:
            pass
        self._studio_theme_key = None
        if getattr(self, "_analysis_ready", False) and self._last_analysis_args is not None:
            if self.analysis_page.winfo_ismapped():
                cur_step = getattr(self, "_analysis_step_idx", 0)
                self._analysis_step_idx = cur_step
                self._render_analysis_studio_from_state(preserve_step=cur_step)
            else:
                self._analysis_ui_dirty = True

    # ------------------------------------------------------------------
    # Build & render report (lazy UI build when page is hidden!)
    # ------------------------------------------------------------------
    def _update_analysis(self, input_text, _output_text, operation, keys=None, preserve_step=0):
        self._cancel_deferred_analysis()
        cipher = self.current_cipher
        if keys is None:
            keys = self.get_key_values()

        self._analysis_error = None
        try:
            report = CryptoAnalyzer.analyze(cipher, input_text, keys, operation, self.lang)
            self._analysis_report = report
            self._analysis_step_idx = min(preserve_step, max(0, len(report.steps) - 1))
        except Exception as err:
            self._analysis_report = None
            self._analysis_error = (cipher, err)
            self._analysis_step_idx = 0

        self._analysis_ready = True
        self._analysis_ui_dirty = True

        # Only spend time updating UI right now if the user is viewing the Analysis page
        if self.analysis_page.winfo_ismapped():
            self._render_analysis_studio_from_state(preserve_step=self._analysis_step_idx)

        try:
            is_rtl = self.language_manager.is_rtl
            self._analysis_bar.pack(side="left" if is_rtl else "right", padx=10, pady=4)
        except Exception:
            pass

    def _render_analysis_studio_from_state(self, preserve_step=None):
        self._last_stage_size = None
        self._last_summary_size = None
        self._timeline_hits = []
        self._timeline_scroll_x = 0

        if self._analysis_error is not None:
            cipher, err = self._analysis_error
            self._render_analysis_error(cipher, err)
            self._analysis_ui_dirty = False
            return

        report = self._analysis_report
        if report is None:
            self._analysis_ui_dirty = False
            return

        if preserve_step is not None:
            self._analysis_step_idx = min(preserve_step, max(0, len(report.steps) - 1))

        self._ensure_studio_scaffold()
        err_card = getattr(self, "_analysis_error_card", None)
        if err_card is not None and err_card.winfo_exists():
            err_card.pack_forget()
        if not self._studio_root.winfo_manager():
            self._studio_root.pack(fill="both", expand=True)

        self._sync_studio_theme_and_lang()
        self._populate_studio_report(report)
        self._render_current_step(animate=False)
        self._layout_analysis_header()

        op_txt = (
            self._L("تشفير", "Encrypt") if report.operation == "encrypt" else self._L("فك التشفير", "Decrypt")
        )
        mode_map = {
            "AR": self._L("عربي (28)", "Arabic 28"),
            "EN": self._L("إنجليزي 26", "English 26"),
            "BIN": self._L("ثنائي (0, 1)", "Binary 0/1"),
            "NUM": self._L("رقمي", "Numeric"),
        }
        self._analysis_op_badge.configure(
            text=f"{op_txt}  ·  {mode_map.get(report.alphabet_mode, report.alphabet_mode)}"
        )
        self._analysis_ui_dirty = False

    def _render_analysis_error(self, cipher, error):
        T = self._T
        studio = getattr(self, "_studio_root", None)
        if studio is not None and studio.winfo_exists():
            studio.pack_forget()

        card = getattr(self, "_analysis_error_card", None)
        if card is None or not card.winfo_exists():
            card = ctk.CTkFrame(
                self.analysis_content,
                fg_color=T["BG_CARD"],
                corner_radius=12,
                border_width=1,
                border_color=T["ERROR"],
            )
            self._analysis_error_card = card
            self._analysis_err_title = ctk.CTkLabel(
                card,
                text="",
                font=AppFonts.SECTION_TITLE,
                text_color=T["ERROR_LIGHT"],
            )
            self._analysis_err_title.pack(padx=20, pady=(16, 6))
            self._analysis_err_body = ctk.CTkLabel(
                card,
                text="",
                font=AppFonts.BODY,
                text_color=T["TEXT_LIGHT"],
                wraplength=800,
            )
            self._analysis_err_body.pack(padx=20, pady=(0, 16))
        else:
            card.configure(fg_color=T["BG_CARD"], border_color=T["ERROR"])
            self._analysis_err_title.configure(text_color=T["ERROR_LIGHT"])
            self._analysis_err_body.configure(text_color=T["TEXT_LIGHT"])

        self._analysis_err_title.configure(
            text="\u26a0\ufe0f  " + self._L("تعذر توليد التحليل لهذه المدخلات", "Unable to analyze these inputs")
        )
        self._analysis_err_body.configure(text=self._fb(f"{cipher}: {error}"))
        if not card.winfo_manager():
            card.pack(fill="x", pady=16)

    # ------------------------------------------------------------------
    # Reusable Studio Scaffold (built once, updated in-place)
    # ------------------------------------------------------------------
    def _ensure_studio_scaffold(self):
        if (
            getattr(self, "_studio_built", False)
            and hasattr(self, "_studio_root")
            and self._studio_root.winfo_exists()
        ):
            return

        T = self._T
        is_rtl = self.language_manager.is_rtl
        anchor = "e" if is_rtl else "w"
        justify = "right" if is_rtl else "left"
        side = "right" if is_rtl else "left"

        root = ctk.CTkFrame(self.analysis_content, fg_color="transparent", corner_radius=0)
        root.pack(fill="both", expand=True)
        self._studio_root = root

        # 1. Overview, Key Chips & I/O Strip rendered on a single lightweight Canvas
        self._summary_card = ctk.CTkFrame(
            root,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._summary_card.pack(fill="x", pady=(0, 10))

        self._summary_canvas = ctk.CTkCanvas(
            self._summary_card,
            height=150,
            bg=T["BG_CARD"],
            highlightthickness=0,
            bd=0,
        )
        self._summary_canvas.pack(fill="x", padx=8, pady=6)
        self._summary_canvas.bind("<Configure>", self._on_summary_configure)

        # 2. Playback Controls + Progress Bar
        self._ctrl_card = ctk.CTkFrame(
            root,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._ctrl_card.pack(fill="x", pady=(0, 10))

        ctrl_top = ctk.CTkFrame(self._ctrl_card, fg_color="transparent")
        ctrl_top.pack(fill="x", padx=14, pady=(10, 6))

        btn_group = ctk.CTkFrame(ctrl_top, fg_color="transparent")
        btn_group.pack(side="left")

        btn_cfg = {
            "height": 34,
            "corner_radius": 8,
            "font": AppFonts.BUTTON_SMALL,
            "fg_color": T["BG_INPUT"],
            "hover_color": T["BG_CARD_HOVER"],
            "text_color": T["TEXT_WHITE"],
            "border_width": 1,
            "border_color": T["BORDER_COLOR"],
        }

        self._an_reset_btn = ctk.CTkButton(btn_group, text="\u23ee", width=40, command=self._analysis_reset, **btn_cfg)
        self._an_reset_btn.pack(side="left", padx=3)

        self._an_prev_btn = ctk.CTkButton(
            btn_group, text="\u25c0 " + self._L("السابق", "Prev"), width=86, command=self._analysis_prev_step, **btn_cfg
        )
        self._an_prev_btn.pack(side="left", padx=3)

        self._an_play_btn = ctk.CTkButton(
            btn_group,
            text="\u25b6 " + self._L("تشغيل", "Play"),
            width=102,
            height=34,
            corner_radius=8,
            font=AppFonts.BUTTON_SMALL,
            fg_color=T["PRIMARY"],
            hover_color=T["PRIMARY_LIGHT"],
            text_color="#ffffff",
            command=self._analysis_toggle_play,
        )
        self._an_play_btn.pack(side="left", padx=4)

        self._an_next_btn = ctk.CTkButton(
            btn_group, text=self._L("التالي", "Next") + " \u25b6", width=86, command=self._analysis_next_step, **btn_cfg
        )
        self._an_next_btn.pack(side="left", padx=3)

        self._an_end_btn = ctk.CTkButton(btn_group, text="\u23ed", width=40, command=self._analysis_end, **btn_cfg)
        self._an_end_btn.pack(side="left", padx=3)

        right_ctrl = ctk.CTkFrame(ctrl_top, fg_color="transparent")
        right_ctrl.pack(side="right")

        self._an_speed_seg = ctk.CTkSegmentedButton(
            right_ctrl,
            values=["0.7x", "1x", "1.8x"],
            command=self._on_speed_change,
            font=AppFonts.MICRO_BOLD,
            selected_color=T["PRIMARY"],
            selected_hover_color=T["PRIMARY_LIGHT"],
            unselected_color=T["BG_INPUT"],
            unselected_hover_color=T["BG_CARD_HOVER"],
            text_color=T["TEXT_WHITE"],
            height=30,
        )
        self._an_speed_seg.set("1x")
        self._an_speed_seg.pack(side="right", padx=(10, 0))

        self._an_step_counter = ctk.CTkLabel(
            right_ctrl,
            text="",
            font=AppFonts.CODE_BOLD,
            text_color=T["PRIMARY_LIGHT"],
        )
        self._an_step_counter.pack(side="right", padx=8)

        self._an_progress = ctk.CTkProgressBar(
            self._ctrl_card,
            height=6,
            corner_radius=3,
            fg_color=T["BG_INPUT"],
            progress_color=T["PRIMARY"],
        )
        self._an_progress.pack(fill="x", padx=14, pady=(0, 10))
        self._an_progress.set(0)

        # 3. Build Stage Container (packed AFTER timeline so bottom timeline never clips)
        stage_grid = ctk.CTkFrame(root, fg_color="transparent")
        stage_grid.grid_columnconfigure(0, weight=3)
        stage_grid.grid_columnconfigure(1, weight=2)
        stage_grid.grid_rowconfigure(0, weight=1)

        self._visual_card = ctk.CTkFrame(
            stage_grid,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._visual_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self._visual_card.grid_rowconfigure(1, weight=1)
        self._visual_card.grid_columnconfigure(0, weight=1)

        self._visual_stage_hdr = ctk.CTkLabel(
            self._visual_card,
            text="\U0001f3ac  " + self._L("المسرح البصري للخوارزمية", "Visual Algorithm Stage"),
            font=AppFonts.CARD_TITLE,
            text_color=T["TEXT_LIGHT"],
            anchor=anchor,
        )
        self._visual_stage_hdr.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 4))

        self._stage_canvas = ctk.CTkCanvas(
            self._visual_card,
            width=600,
            height=330,
            bg=T["BG_INPUT"],
            highlightthickness=1,
            highlightbackground=T["BORDER_COLOR"],
            bd=0,
        )
        self._stage_canvas.grid(row=1, column=0, sticky="nsew", padx=14, pady=(4, 14))
        self._stage_canvas.bind("<Configure>", self._on_stage_configure)

        self._info_card = ctk.CTkFrame(
            stage_grid,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._info_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        self._step_phase_badge = ctk.CTkLabel(
            self._info_card,
            text="",
            font=AppFonts.MICRO_BOLD,
            fg_color=T.get("PRIMARY_SUBTLE", T["BG_INPUT"]),
            text_color=T["PRIMARY_LIGHT"],
            corner_radius=6,
            padx=10,
            pady=3,
        )
        self._step_phase_badge.pack(anchor=anchor, padx=16, pady=(10, 2))

        self._step_title_lbl = ctk.CTkLabel(
            self._info_card,
            text="",
            font=AppFonts.SECTION_TITLE,
            text_color=T["TEXT_WHITE"],
            anchor=anchor,
            justify=justify,
            wraplength=390,
        )
        self._step_title_lbl.pack(fill="x", padx=16, pady=(2, 8))

        # Focus token transformation row (direct grid labels, zero extra box frames)
        self._focus_row = ctk.CTkFrame(self._info_card, fg_color=T["BG_INPUT"], corner_radius=10)
        self._focus_row.pack(fill="x", padx=16, pady=(0, 8))
        self._focus_row.grid_columnconfigure((0, 2), weight=1)

        self._focus_in_hdr = ctk.CTkLabel(
            self._focus_row, text=self._L("المدخل الحالي", "Active Input"), font=AppFonts.MICRO, text_color=T["TEXT_GRAY"]
        )
        self._focus_in_hdr.grid(row=0, column=0, padx=8, pady=(8, 0))

        self._step_in_lbl = ctk.CTkLabel(
            self._focus_row, text="", font=AppFonts.CODE_LARGE_BOLD, text_color=T.get("PLAIN_BADGE", "#38bdf8")
        )
        self._step_in_lbl.grid(row=1, column=0, padx=8, pady=(0, 8))

        self._focus_arrow_lbl = ctk.CTkLabel(
            self._focus_row, text="\u27a1", font=("Segoe UI", 18, "bold"), text_color=T["PRIMARY_LIGHT"]
        )
        self._focus_arrow_lbl.grid(row=0, column=1, rowspan=2, padx=4)

        self._focus_out_hdr = ctk.CTkLabel(
            self._focus_row, text=self._L("المخرج", "Output"), font=AppFonts.MICRO, text_color=T["TEXT_GRAY"]
        )
        self._focus_out_hdr.grid(row=0, column=2, padx=8, pady=(8, 0))

        self._step_out_lbl = ctk.CTkLabel(
            self._focus_row, text="", font=AppFonts.CODE_LARGE_BOLD, text_color=T["SUCCESS_LIGHT"]
        )
        self._step_out_lbl.grid(row=1, column=2, padx=8, pady=(0, 8))

        # Formula box (strictly LTR monospace)
        self._formula_box = ctk.CTkFrame(
            self._info_card,
            fg_color=T.get("BG_CODE", T["BG_INPUT"]),
            corner_radius=8,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._formula_box.pack(fill="x", padx=16, pady=(0, 10))
        self._formula_hdr_lbl = ctk.CTkLabel(
            self._formula_box,
            text=self._L("المعادلة / العملية:", "Formula / Operation:"),
            font=AppFonts.MICRO_BOLD,
            text_color=T["TEXT_GRAY"],
            anchor=anchor,
        )
        self._formula_hdr_lbl.pack(fill="x", padx=10, pady=(6, 0))
        self._step_formula_lbl = ctk.CTkLabel(
            self._formula_box,
            text="",
            font=AppFonts.CODE_SMALL_BOLD,
            text_color=T["ACCENT"],
            anchor="w",
            justify="left",
            wraplength=360,
        )
        self._step_formula_lbl.pack(fill="x", padx=10, pady=(2, 8))

        # Explanation box
        self._expl_box = ctk.CTkFrame(self._info_card, fg_color=T["BG_INPUT"], corner_radius=8)
        self._expl_box.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        self._expl_hdr_lbl = ctk.CTkLabel(
            self._expl_box,
            text=self._L("شرح المرحلة الحالية:", "Step Explanation:"),
            font=AppFonts.MICRO_BOLD,
            text_color=T["PRIMARY_LIGHT"],
            anchor=anchor,
        )
        self._expl_hdr_lbl.pack(fill="x", padx=12, pady=(8, 2))
        self._step_expl_lbl = ctk.CTkLabel(
            self._expl_box,
            text="",
            font=AppFonts.BODY,
            text_color=T["TEXT_LIGHT"],
            anchor=anchor,
            justify=justify,
            wraplength=360,
        )
        self._step_expl_lbl.pack(fill="x", padx=12, pady=(0, 10))

        # Intermediate running output
        self._inter_box = ctk.CTkFrame(
            self._info_card,
            fg_color=T["BG_INPUT"],
            corner_radius=8,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._inter_box.pack(fill="x", padx=16, pady=(0, 10))
        self._inter_hdr_lbl = ctk.CTkLabel(
            self._inter_box,
            text=self._L("النتيجة الوسيطة التراكمية:", "Intermediate Result:"),
            font=AppFonts.MICRO_BOLD,
            text_color=T["TEXT_GRAY"],
            anchor=anchor,
        )
        self._inter_hdr_lbl.pack(fill="x", padx=10, pady=(6, 0))
        self._step_inter_lbl = ctk.CTkLabel(
            self._inter_box,
            text="—",
            font=AppFonts.CODE_SMALL_BOLD,
            text_color=T["SUCCESS_LIGHT"],
            anchor="w",
            justify="left",
            wraplength=360,
        )
        self._step_inter_lbl.pack(fill="x", padx=10, pady=(2, 8))

        # 4. Interactive Step Timeline (packed side="bottom" BEFORE stage_grid so it never clips)
        self._timeline_card = ctk.CTkFrame(
            root,
            fg_color=T["BG_CARD"],
            corner_radius=AppSizes.CARD_RADIUS,
            border_width=1,
            border_color=T["BORDER_COLOR"],
        )
        self._timeline_card.pack(side="bottom", fill="x", pady=(0, 4))

        tl_header = ctk.CTkFrame(self._timeline_card, fg_color="transparent")
        tl_header.pack(fill="x", padx=14, pady=(8, 4))
        self._tl_hdr_lbl = ctk.CTkLabel(
            tl_header,
            text="\u25c8  " + self._L("جدول الخطوات التفاعلي (اضغط على أي خطوة للانتقال إليها)", "Step Timeline (click any step to jump)"),
            font=AppFonts.CAPTION_BOLD,
            text_color=T["TEXT_LIGHT"],
            anchor=anchor,
        )
        self._tl_hdr_lbl.pack(side=side)

        self._tl_trunc_lbl = ctk.CTkLabel(
            tl_header,
            text="",
            font=AppFonts.MICRO,
            text_color=T["WARNING_LIGHT"],
        )
        self._tl_trunc_lbl.pack(side="left" if is_rtl else "right")

        self._timeline_canvas = ctk.CTkCanvas(
            self._timeline_card,
            height=46,
            bg=T["BG_INPUT"],
            highlightthickness=1,
            highlightbackground=T["BORDER_COLOR"],
            bd=0,
            cursor="hand2",
        )
        self._timeline_canvas.pack(fill="x", padx=12, pady=(2, 8))
        self._timeline_canvas.bind("<Button-1>", self._on_timeline_click)
        self._timeline_canvas.bind("<MouseWheel>", self._on_timeline_wheel)
        self._timeline_canvas.bind("<Configure>", lambda _e: self._draw_timeline_strip())

        stage_grid.pack(fill="both", expand=True, pady=(0, 8))

        self._studio_built = True
        self._studio_theme_key = (self.current_theme_name, self.lang)

    def _sync_studio_theme_and_lang(self):
        key = (self.current_theme_name, self.lang)
        if getattr(self, "_studio_theme_key", None) == key:
            return

        T = self._T
        is_rtl = self.language_manager.is_rtl
        anchor = "e" if is_rtl else "w"
        justify = "right" if is_rtl else "left"
        side = "right" if is_rtl else "left"

        for card in (self._summary_card, self._ctrl_card, self._visual_card, self._info_card, self._timeline_card):
            card.configure(fg_color=T["BG_CARD"], border_color=T["BORDER_COLOR"])

        self._summary_canvas.configure(bg=T["BG_CARD"], highlightbackground=T["BG_CARD"])

        for btn in (self._an_reset_btn, self._an_prev_btn, self._an_next_btn, self._an_end_btn):
            btn.configure(
                fg_color=T["BG_INPUT"],
                hover_color=T["BG_CARD_HOVER"],
                text_color=T["TEXT_WHITE"],
                border_color=T["BORDER_COLOR"],
            )
        self._an_prev_btn.configure(text="\u25c0 " + self._L("السابق", "Prev"))
        self._an_next_btn.configure(text=self._L("التالي", "Next") + " \u25b6")

        play_txt = "\u23f8 " + self._L("إيقاف", "Pause") if self._analysis_playing else "\u25b6 " + self._L("تشغيل", "Play")
        self._an_play_btn.configure(text=play_txt, fg_color=T["PRIMARY"], hover_color=T["PRIMARY_LIGHT"])

        self._an_speed_seg.configure(
            selected_color=T["PRIMARY"],
            selected_hover_color=T["PRIMARY_LIGHT"],
            unselected_color=T["BG_INPUT"],
            unselected_hover_color=T["BG_CARD_HOVER"],
            text_color=T["TEXT_WHITE"],
        )
        self._an_step_counter.configure(text_color=T["PRIMARY_LIGHT"])
        self._an_progress.configure(fg_color=T["BG_INPUT"], progress_color=T["PRIMARY"])

        self._visual_stage_hdr.configure(
            text="\U0001f3ac  " + self._L("المسرح البصري للخوارزمية", "Visual Algorithm Stage"),
            text_color=T["TEXT_LIGHT"],
            anchor=anchor,
        )
        self._stage_canvas.configure(bg=T["BG_INPUT"], highlightbackground=T["BORDER_COLOR"])

        self._step_phase_badge.configure(fg_color=T.get("PRIMARY_SUBTLE", T["BG_INPUT"]), text_color=T["PRIMARY_LIGHT"])
        self._step_phase_badge.pack_forget()
        self._step_phase_badge.pack(anchor=anchor, padx=16, pady=(10, 2), before=self._step_title_lbl)

        self._step_title_lbl.configure(text_color=T["TEXT_WHITE"], anchor=anchor, justify=justify)
        self._focus_row.configure(fg_color=T["BG_INPUT"])
        self._focus_in_hdr.configure(text=self._L("المدخل الحالي", "Active Input"), text_color=T["TEXT_GRAY"])
        self._step_in_lbl.configure(text_color=T.get("PLAIN_BADGE", "#38bdf8"))
        self._focus_arrow_lbl.configure(text_color=T["PRIMARY_LIGHT"])
        self._focus_out_hdr.configure(text=self._L("المخرج", "Output"), text_color=T["TEXT_GRAY"])
        self._step_out_lbl.configure(text_color=T["SUCCESS_LIGHT"])

        self._formula_box.configure(fg_color=T.get("BG_CODE", T["BG_INPUT"]), border_color=T["BORDER_COLOR"])
        self._formula_hdr_lbl.configure(
            text=self._L("المعادلة / العملية:", "Formula / Operation:"),
            text_color=T["TEXT_GRAY"],
            anchor=anchor,
        )
        self._step_formula_lbl.configure(text_color=T["ACCENT"])

        self._expl_box.configure(fg_color=T["BG_INPUT"])
        self._expl_hdr_lbl.configure(
            text=self._L("شرح المرحلة الحالية:", "Step Explanation:"),
            text_color=T["PRIMARY_LIGHT"],
            anchor=anchor,
        )
        self._step_expl_lbl.configure(text_color=T["TEXT_LIGHT"], anchor=anchor, justify=justify)

        self._inter_box.configure(fg_color=T["BG_INPUT"], border_color=T["BORDER_COLOR"])
        self._inter_hdr_lbl.configure(
            text=self._L("النتيجة الوسيطة التراكمية:", "Intermediate Result:"),
            text_color=T["TEXT_GRAY"],
            anchor=anchor,
        )
        self._step_inter_lbl.configure(text_color=T["SUCCESS_LIGHT"])

        self._tl_hdr_lbl.configure(
            text="\u25c8  " + self._L("جدول الخطوات التفاعلي (اضغط على أي خطوة للانتقال إليها)", "Step Timeline (click any step to jump)"),
            text_color=T["TEXT_LIGHT"],
            anchor=anchor,
        )
        self._tl_hdr_lbl.pack_forget()
        self._tl_trunc_lbl.pack_forget()
        self._tl_hdr_lbl.pack(side=side)
        self._tl_trunc_lbl.configure(text_color=T["WARNING_LIGHT"])
        self._tl_trunc_lbl.pack(side="left" if is_rtl else "right")

        self._timeline_canvas.configure(bg=T["BG_INPUT"], highlightbackground=T["BORDER_COLOR"])
        self._studio_theme_key = key

    def _populate_studio_report(self, report: AnalysisReport):
        if report.truncated:
            self._tl_trunc_lbl.configure(
                text=self._L(
                    f"عرض تفصيلي لأول جزء من ({report.total_items}) عنصرًا — الناتج النهائي كامل",
                    f"Detailed steps capped for speed ({report.total_items} total) — final output is complete",
                )
            )
        else:
            self._tl_trunc_lbl.configure(text="")
        self._draw_summary_canvas()

    def _on_summary_configure(self, event):
        size = (event.width, event.height)
        if getattr(self, "_last_summary_size", None) == size:
            return
        self._last_summary_size = size
        self._draw_summary_canvas()

    def _draw_summary_canvas(self):
        canvas = getattr(self, "_summary_canvas", None)
        report = getattr(self, "_analysis_report", None)
        if canvas is None or report is None:
            return
        try:
            if not canvas.winfo_exists():
                return
        except Exception:
            return

        T = self._T
        is_rtl = self.language_manager.is_rtl
        canvas.configure(bg=T["BG_CARD"], highlightbackground=T["BG_CARD"])
        canvas.delete("all")

        w = max(int(canvas.winfo_width() or 0), 820)

        # 1. Overview line(s)
        ov_x = w - 12 if is_rtl else 12
        ov_id = canvas.create_text(
            ov_x,
            8,
            text=self._fb(report.overview),
            font=AppFonts.BODY,
            fill=T["TEXT_LIGHT"],
            anchor="ne" if is_rtl else "nw",
            width=max(320, w - 24),
            justify="right" if is_rtl else "left",
        )
        ov_bbox = canvas.bbox(ov_id)
        cur_y = (ov_bbox[3] + 10) if ov_bbox else 34

        # 2. Key parameter chips
        if report.key_summary:
            chip_h = 38
            gap = 8
            chip_y = cur_y
            cursor_x = w - 12 if is_rtl else 12

            for lbl, val in report.key_summary:
                t1 = canvas.create_text(
                    0, 0, text=self._fb(lbl), font=AppFonts.MICRO_BOLD, fill=T["TEXT_GRAY"], anchor="center"
                )
                t2 = canvas.create_text(
                    0, 0, text=str(val), font=AppFonts.CODE_SMALL_BOLD, fill=T["PRIMARY_LIGHT"], anchor="center"
                )
                b1 = canvas.bbox(t1) or (0, 0, 60, 12)
                b2 = canvas.bbox(t2) or (0, 0, 60, 14)
                chip_w = max(92, max(b1[2] - b1[0], b2[2] - b2[0]) + 24)

                if is_rtl:
                    if cursor_x - chip_w < 12 and cursor_x < w - 12:
                        cursor_x = w - 12
                        chip_y += chip_h + 6
                    rx1 = cursor_x
                    rx0 = rx1 - chip_w
                    cursor_x = rx0 - gap
                else:
                    if cursor_x + chip_w > w - 12 and cursor_x > 12:
                        cursor_x = 12
                        chip_y += chip_h + 6
                    rx0 = cursor_x
                    rx1 = rx0 + chip_w
                    cursor_x = rx1 + gap

                mid_x = (rx0 + rx1) / 2
                canvas.coords(t1, mid_x, chip_y + 12)
                canvas.coords(t2, mid_x, chip_y + 27)
                rect_id = canvas.create_rectangle(
                    rx0, chip_y, rx1, chip_y + chip_h, fill=T["BG_INPUT"], outline=T["BORDER_COLOR"], width=1
                )
                canvas.tag_lower(rect_id, t1)

            cur_y = chip_y + chip_h + 10

        # 3. Divider & 3-column I/O Strip
        canvas.create_line(12, cur_y, w - 12, cur_y, fill=T["BORDER_COLOR"])
        io_y = cur_y + 8
        io_h = 48
        col_gap = 10
        col_w = max(140.0, (w - 24 - 2 * col_gap) / 3.0)

        io_cols = [
            (self._L("النص الأصلي", "Original Text"), report.original_text, T.get("PLAIN_BADGE", "#38bdf8")),
            (self._L("النص المُجهّز", "Prepared Input"), report.prepared_text, T.get("KEY_BADGE", T["ACCENT"])),
            (self._L("الناتج النهائي", "Final Output"), report.final_output, T.get("CIPHER_BADGE", T["SUCCESS_LIGHT"])),
        ]
        if is_rtl:
            io_cols = list(reversed(io_cols))

        max_chars = max(18, int((col_w - 24) / 7.6))
        for idx, (col_title, raw_val, accent_col) in enumerate(io_cols):
            bx0 = 12 + idx * (col_w + col_gap)
            bx1 = bx0 + col_w
            canvas.create_rectangle(
                bx0, io_y, bx1, io_y + io_h, fill=T["BG_INPUT"], outline=T["BORDER_COLOR"], width=1
            )
            tx = bx1 - 10 if is_rtl else bx0 + 10
            canvas.create_text(
                tx,
                io_y + 13,
                text=self._fb(col_title),
                font=AppFonts.MICRO_BOLD,
                fill=T["TEXT_GRAY"],
                anchor="e" if is_rtl else "w",
            )
            clean_val = (raw_val or "").replace("\n", " ")
            short_val = clean_val if len(clean_val) <= max_chars else clean_val[:max_chars] + "…"
            canvas.create_text(
                bx0 + 10,
                io_y + 34,
                text=short_val or "—",
                font=AppFonts.CODE_SMALL_BOLD,
                fill=accent_col,
                anchor="w",
            )

        target_h = max(136, min(230, int(io_y + io_h + 6)))
        try:
            cur_h = int(float(canvas.cget("height")))
        except Exception:
            cur_h = 0
        if abs(cur_h - target_h) > 2:
            canvas.configure(height=target_h)

    # ------------------------------------------------------------------
    # Playback Actions
    # ------------------------------------------------------------------
    def _on_speed_change(self, val: str):
        mapping = {"0.7x": 2000, "1x": 1400, "1.8x": 750}
        self._analysis_speed_ms = mapping.get(val, 1400)

    def _jump_to_step(self, idx: int, from_play: bool = False):
        report = getattr(self, "_analysis_report", None)
        if not report or not report.steps:
            return
        if not from_play:
            self._stop_analysis_timers()
        self._analysis_step_idx = max(0, min(idx, len(report.steps) - 1))
        self._render_current_step(animate=True)

    def _analysis_reset(self):
        self._jump_to_step(0)

    def _analysis_end(self):
        report = getattr(self, "_analysis_report", None)
        if report:
            self._jump_to_step(len(report.steps) - 1)

    def _analysis_prev_step(self):
        if self._analysis_step_idx > 0:
            self._jump_to_step(self._analysis_step_idx - 1)

    def _analysis_next_step(self):
        report = getattr(self, "_analysis_report", None)
        if report and self._analysis_step_idx < len(report.steps) - 1:
            self._jump_to_step(self._analysis_step_idx + 1)

    def _analysis_toggle_play(self):
        report = getattr(self, "_analysis_report", None)
        if not report or not report.steps:
            return
        if self._analysis_playing:
            self._stop_analysis_timers()
            return
        if self._analysis_step_idx >= len(report.steps) - 1:
            self._analysis_step_idx = 0
            self._render_current_step(animate=True)
        self._analysis_playing = True
        self._an_play_btn.configure(text="\u23f8 " + self._L("إيقاف", "Pause"))
        self._schedule_next_play_tick()

    def _schedule_next_play_tick(self):
        if not self._analysis_playing:
            return
        self._analysis_play_after = self.after(self._analysis_speed_ms, self._on_play_tick)

    def _on_play_tick(self):
        self._analysis_play_after = None
        if not self._analysis_playing or not self.analysis_page.winfo_ismapped():
            self._stop_analysis_timers()
            return
        report = self._analysis_report
        if not report or self._analysis_step_idx >= len(report.steps) - 1:
            self._stop_analysis_timers()
            return
        self._jump_to_step(self._analysis_step_idx + 1, from_play=True)
        if self._analysis_step_idx < len(report.steps) - 1:
            self._schedule_next_play_tick()
        else:
            self._stop_analysis_timers()

    # ------------------------------------------------------------------
    # Render Current Step + Smooth Purposeful Canvas Animation
    # ------------------------------------------------------------------
    def _render_current_step(self, animate: bool = True):
        report = self._analysis_report
        if not report or not report.steps:
            return
        idx = self._analysis_step_idx
        total = len(report.steps)
        step: AnalysisStep = report.steps[idx]

        phase_names = {
            "prep": self._L("مرحلة التجهيز", "Preparation"),
            "key": self._L("إعداد المفتاح", "Key Setup"),
            "exchange": self._L("تبادل عام", "Public Exchange"),
            "transform": self._L("التحويل", "Transformation"),
            "round": self._L("جولة Feistel", "Feistel Round"),
            "output": self._L("النتيجة النهائية", "Final Output"),
        }
        self._step_phase_badge.configure(text=phase_names.get(step.phase, step.phase))
        self._step_title_lbl.configure(text=self._fb(step.title))
        self._step_in_lbl.configure(text=step.input_focus or "—")
        self._step_out_lbl.configure(text=step.output_focus or "—")
        self._step_formula_lbl.configure(text=step.formula or "—")
        self._step_expl_lbl.configure(text=self._fb(step.explanation))
        self._step_inter_lbl.configure(text=step.intermediate if step.intermediate else "—")

        self._an_step_counter.configure(
            text=self._L(f"الخطوة {idx + 1} من {total}", f"Step {idx + 1} / {total}")
        )
        self._an_progress.set((idx + 1) / total)

        self._an_prev_btn.configure(state="normal" if idx > 0 else "disabled")
        self._an_reset_btn.configure(state="normal" if idx > 0 else "disabled")
        self._an_next_btn.configure(state="normal" if idx < total - 1 else "disabled")
        self._an_end_btn.configure(state="normal" if idx < total - 1 else "disabled")

        self._draw_timeline_strip()

        if getattr(self, "_analysis_anim_after", None):
            try:
                self.after_cancel(self._analysis_anim_after)
            except Exception:
                pass
            self._analysis_anim_after = None

        if animate:
            self._run_step_animation(frame=0, total_frames=8)
        else:
            self._draw_active_visual(progress=1.0)

    def _run_step_animation(self, frame: int, total_frames: int):
        if not hasattr(self, "_stage_canvas") or not self._stage_canvas.winfo_exists():
            return
        t = min(1.0, frame / max(1, total_frames))
        # Ease-out cubic
        eased = 1.0 - (1.0 - t) ** 3
        self._draw_active_visual(progress=eased)
        if frame < total_frames:
            self._analysis_anim_after = self.after(22, lambda: self._run_step_animation(frame + 1, total_frames))
        else:
            self._analysis_anim_after = None

    # ------------------------------------------------------------------
    # Canvas Timeline Strip & Stage Configure Debounce (zero flicker)
    # ------------------------------------------------------------------
    def _on_stage_configure(self, event):
        size = (event.width, event.height)
        if getattr(self, "_last_stage_size", None) == size:
            return
        self._last_stage_size = size
        self._draw_active_visual(progress=1.0)

    def _draw_timeline_strip(self):
        canvas = getattr(self, "_timeline_canvas", None)
        report = getattr(self, "_analysis_report", None)
        if canvas is None or report is None or not report.steps:
            return
        try:
            if not canvas.winfo_exists():
                return
        except Exception:
            return

        T = self._T
        canvas.configure(bg=T["BG_INPUT"], highlightbackground=T["BORDER_COLOR"])
        canvas.delete("all")
        self._timeline_hits = []

        w = max(int(canvas.winfo_width() or 0), 600)
        h = max(int(canvas.winfo_height() or 0), 46)
        pill_w, pill_h, gap = 108, 30, 8
        total = len(report.steps)
        content_w = total * (pill_w + gap) + 12
        max_scroll = max(0, content_w - w)

        active = self._analysis_step_idx
        active_x = 8 + active * (pill_w + gap)
        scroll_x = getattr(self, "_timeline_scroll_x", 0)
        if active_x - scroll_x < 8:
            scroll_x = max(0, active_x - 24)
        elif active_x + pill_w - scroll_x > w - 8:
            scroll_x = min(max_scroll, active_x + pill_w - w + 24)
        scroll_x = max(0, min(scroll_x, max_scroll))
        self._timeline_scroll_x = scroll_x

        y0 = (h - pill_h) // 2
        y1 = y0 + pill_h

        for idx, step in enumerate(report.steps):
            x0 = 8 + idx * (pill_w + gap) - scroll_x
            x1 = x0 + pill_w
            if x1 < -10 or x0 > w + 10:
                continue
            if idx == active:
                bg, ol, fg, bw = T["PRIMARY"], T["PRIMARY_LIGHT"], "#ffffff", 2
            elif idx < active:
                bg, ol, fg, bw = T.get("PRIMARY_SUBTLE", T["BG_CARD"]), T["BORDER_COLOR"], T["TEXT_LIGHT"], 1
            else:
                bg, ol, fg, bw = T["BG_CARD"], T["BORDER_COLOR"], T["TEXT_GRAY"], 1
            canvas.create_rectangle(x0, y0, x1, y1, fill=bg, outline=ol, width=bw)
            tok = step.input_focus if step.input_focus is not None else ""
            if tok and not tok.strip():
                tok_disp = "[\u2423]"
            elif tok:
                tok_disp = tok[:9]
            else:
                tok_disp = step.phase
            lbl = f"{idx + 1}. {tok_disp}"
            canvas.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=lbl, font=AppFonts.MICRO_BOLD, fill=fg)
            self._timeline_hits.append((x0, y0, x1, y1, idx))

    def _on_timeline_click(self, event):
        for x0, y0, x1, y1, idx in getattr(self, "_timeline_hits", ()):
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                self._jump_to_step(idx)
                return

    def _on_timeline_wheel(self, event):
        report = getattr(self, "_analysis_report", None)
        canvas = getattr(self, "_timeline_canvas", None)
        if not report or canvas is None:
            return
        w = max(int(canvas.winfo_width() or 0), 600)
        max_scroll = max(0, len(report.steps) * 116 + 12 - w)
        delta = -60 if getattr(event, "delta", 0) > 0 else 60
        self._timeline_scroll_x = max(0, min(max_scroll, getattr(self, "_timeline_scroll_x", 0) + delta))
        self._draw_timeline_strip()

    # ------------------------------------------------------------------
    # Visual Stage Renderers (1 per visual_kind)
    # ------------------------------------------------------------------
    def _draw_active_visual(self, progress: float = 1.0):
        canvas = getattr(self, "_stage_canvas", None)
        report = getattr(self, "_analysis_report", None)
        if canvas is None or report is None:
            return
        try:
            if not canvas.winfo_exists():
                return
        except Exception:
            return

        T = self._T
        canvas.configure(bg=T["BG_INPUT"], highlightbackground=T["BORDER_COLOR"])
        canvas.delete("all")
        w = max(int(canvas.winfo_width() or 0), 540)
        h = max(int(canvas.winfo_height() or 0), 330)
        step = report.steps[self._analysis_step_idx]
        kind = step.visual_kind
        data = step.visual_data

        if kind == "caesar_wheel":
            self._draw_caesar_wheel(canvas, w, h, data, progress)
        elif kind == "affine_ring":
            self._draw_affine_ring(canvas, w, h, data, progress)
        elif kind == "vigenere_strip":
            self._draw_vigenere_strip(canvas, w, h, data, progress)
        elif kind == "playfair_grid":
            self._draw_playfair_grid(canvas, w, h, data, progress)
        elif kind == "hill_matrix":
            self._draw_hill_matrix(canvas, w, h, data, progress)
        elif kind == "dh_flow":
            self._draw_dh_flow(canvas, w, h, data, progress)
        elif kind == "rsa_power":
            self._draw_rsa_power(canvas, w, h, data, progress)
        elif kind == "sdes_round":
            self._draw_sdes_round(canvas, w, h, data, progress)
        elif kind == "des_round":
            self._draw_des_round(canvas, w, h, data, progress)
        else:
            self._draw_summary_stage(canvas, w, h, data, progress)

    def _draw_caesar_wheel(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        cx, cy = w * 0.42, h * 0.5
        R = min(w * 0.35, h * 0.43)
        Rb = R * 0.72
        hub = R * 0.32
        alphabet = d["alphabet"]
        modulus = d["modulus"]
        plain_idx = d["plain_idx"]
        res_idx = d["res_idx"]
        shift = d["shift"]
        is_alpha = d.get("is_alpha", True)

        def pos(idx_val: float, rad: float):
            ang = math.radians(90 - idx_val * (360.0 / modulus))
            return cx + rad * math.cos(ang), cy - rad * math.sin(ang)

        canvas.create_oval(cx - R, cy - R, cx + R, cy + R, fill=T["BG_CARD"], outline=T["BORDER_COLOR"], width=2)
        canvas.create_oval(cx - Rb, cy - Rb, cx + Rb, cy + Rb, fill=T["BG_DARK"], outline=T["PRIMARY"], width=2)

        for i in range(modulus):
            x1, y1 = pos(i, Rb - 8)
            x2, y2 = pos(i, R - 2)
            canvas.create_line(x1, y1, x2, y2, fill=T["BORDER_COLOR"], width=1)
            lx, ly = pos(i, (R + Rb) * 0.5)
            col = T["TEXT_GRAY"]
            if is_alpha and i == plain_idx:
                col = T.get("PLAIN_BADGE", "#38bdf8")
            elif is_alpha and i == res_idx:
                col = T["SUCCESS_LIGHT"]
            canvas.create_text(lx, ly, text=alphabet[i], font=("Segoe UI", 9, "bold"), fill=col)

        if is_alpha:
            # Interpolated sweep pointer
            delta = (res_idx - plain_idx) % modulus
            if shift < 0 and delta > 0:
                delta -= modulus
            cur_idx = plain_idx + delta * p
            px, py = pos(plain_idx, R * 0.88)
            tx, ty = pos(cur_idx, R * 0.88)
            rx, ry = pos(res_idx, R * 0.88)

            canvas.create_oval(px - 10, py - 10, px + 10, py + 10, fill=T.get("PLAIN_BADGE", "#38bdf8"), outline="#ffffff", width=2)
            canvas.create_text(px, py, text=alphabet[plain_idx], font=("Segoe UI", 9, "bold"), fill="#06283d")

            canvas.create_line(cx, cy, tx, ty, arrow="last", width=3, fill=T["ACCENT"])
            if p >= 0.85:
                canvas.create_oval(rx - 10, ry - 10, rx + 10, ry + 10, fill=T["SUCCESS"], outline="#ffffff", width=2)
                canvas.create_text(rx, ry, text=alphabet[res_idx], font=("Segoe UI", 9, "bold"), fill="#ffffff")

            canvas.create_oval(cx - hub, cy - hub, cx + hub, cy + hub, fill=T.get("PRIMARY_SUBTLE", T["BG_CARD"]), outline=T["PRIMARY_LIGHT"], width=2)
            canvas.create_text(cx, cy - 10, text=f"{d['char']} {shift:+d}", font=AppFonts.CODE_SMALL_BOLD, fill=T["PRIMARY_LIGHT"])
            canvas.create_text(cx, cy + 12, text=d["out_char"], font=("Segoe UI", 18, "bold"), fill=T["SUCCESS_LIGHT"])
        else:
            canvas.create_oval(cx - hub, cy - hub, cx + hub, cy + hub, fill=T["BG_CARD"], outline=T["TEXT_MUTED"], width=2)
            canvas.create_text(cx, cy, text=d.get("char", "␣") if d.get("char", "").strip() else "␣", font=("Segoe UI", 22, "bold"), fill=T["TEXT_GRAY"])

        # Info sidebar inside canvas
        ix = w * 0.78
        canvas.create_rectangle(ix - 95, 28, w - 16, h - 28, fill=T["BG_CARD"], outline=T["BORDER_COLOR"], width=1)
        canvas.create_text(ix, 58, text=d["mod_label"].upper(), font=AppFonts.CODE_BOLD, fill=T["PRIMARY_LIGHT"])
        canvas.create_text(ix, 96, text=f"Shift: {shift:+d}", font=AppFonts.CODE_BOLD, fill=T["ACCENT"])
        if is_alpha:
            canvas.create_text(ix, 140, text=f"x = {plain_idx} ({d['char']})", font=AppFonts.CODE_SMALL, fill=T.get("PLAIN_BADGE", "#38bdf8"))
            canvas.create_text(ix, 174, text=f"y = {res_idx} ({d['out_char']})", font=AppFonts.CODE_SMALL_BOLD, fill=T["SUCCESS_LIGHT"])
        else:
            canvas.create_text(ix, 150, text=self._L("تمرير كما هو", "Pass-through"), font=AppFonts.CAPTION_BOLD, fill=T["TEXT_MUTED"])

    def _draw_affine_ring(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        cx, cy = w * 0.34, h * 0.5
        R = min(w * 0.28, h * 0.40)
        inn = R * 0.66
        alphabet = d["alphabet"]
        modulus = d["modulus"]
        plain_idx = d["plain_idx"]
        res_idx = d["res_idx"]
        m, k, inv_m = d["m"], d["k"], d["inv_m"]
        is_alpha = d.get("is_alpha", True)
        op = d["operation"]

        def pos(idx_val: float, rad: float):
            ang = math.radians(90 - idx_val * (360.0 / modulus))
            return cx + rad * math.cos(ang), cy - rad * math.sin(ang)

        canvas.create_oval(cx - R, cy - R, cx + R, cy + R, fill=T["BG_CARD"], outline=T["SECONDARY"], width=2)
        canvas.create_oval(cx - inn, cy - inn, cx + inn, cy + inn, fill=T["BG_DARK"], outline=T["BORDER_COLOR"], width=2)

        for i in range(modulus):
            ox, oy = pos(i, R + 12)
            ix, iy = pos(i, inn - 10)
            col_o = T.get("PLAIN_BADGE", "#38bdf8") if (is_alpha and i == plain_idx) else T["TEXT_GRAY"]
            col_i = T["SUCCESS_LIGHT"] if (is_alpha and i == res_idx) else T["TEXT_MUTED"]
            canvas.create_text(ox, oy, text=alphabet[i], font=("Segoe UI", 8, "bold"), fill=col_o)
            canvas.create_text(ix, iy, text=alphabet[i], font=("Segoe UI", 8, "bold"), fill=col_i)

        if is_alpha:
            px, py = pos(plain_idx, R)
            rx, ry = pos(res_idx, inn)
            cur_x = px + (rx - px) * p
            cur_y = py + (ry - py) * p
            canvas.create_oval(px - 9, py - 9, px + 9, py + 9, fill=T.get("PLAIN_BADGE", "#38bdf8"), outline="#ffffff", width=2)
            canvas.create_line(px, py, cur_x, cur_y, arrow="last", width=3, fill=T["ACCENT"])
            if p >= 0.85:
                canvas.create_oval(rx - 9, ry - 9, rx + 9, ry + 9, fill=T["SUCCESS"], outline="#ffffff", width=2)

        # Equation panel on right
        px0 = w * 0.60
        canvas.create_rectangle(px0, 26, w - 16, h - 26, fill=T["BG_CARD"], outline=T["BORDER_COLOR"], width=1)
        mid_x = (px0 + w - 16) / 2
        canvas.create_text(mid_x, 56, text=f"m={m}, k={k}, m⁻¹={inv_m}", font=AppFonts.CODE_BOLD, fill=T["SECONDARY"])
        if is_alpha:
            if op == "encrypt":
                expr = f"({m} × {plain_idx} + {k}) {d['mod_label']}"
            else:
                expr = f"{inv_m} × ({plain_idx} - {k}) {d['mod_label']}"
            canvas.create_text(mid_x, 108, text=f"{alphabet[plain_idx]} (idx={plain_idx})", font=("Segoe UI", 16, "bold"), fill=T.get("PLAIN_BADGE", "#38bdf8"))
            canvas.create_text(mid_x, 155, text=expr, font=AppFonts.CODE_BOLD, fill=T["ACCENT"])
            canvas.create_text(mid_x, 200, text=f"= {res_idx}", font=AppFonts.CODE_LARGE_BOLD, fill=T["TEXT_WHITE"])
            canvas.create_text(mid_x, 245, text=alphabet[res_idx], font=("Segoe UI", 26, "bold"), fill=T["SUCCESS_LIGHT"])
        else:
            canvas.create_text(mid_x, h * 0.5, text=self._L("رمز غير أبجدي", "Non-alphabetic"), font=AppFonts.BODY_BOLD, fill=T["TEXT_MUTED"])

    def _draw_vigenere_strip(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        alphabet = d["alphabet"]
        modulus = d["modulus"]
        stream = d.get("aligned_stream", [])[:16]
        active_pos = d.get("active_pos", -1)
        op = d["operation"]
        is_alpha = d.get("is_alpha", True)

        # Top section: Aligned Plaintext vs Keyword Stream
        if stream:
            cell_w = min(32, max(20, (w - 90) // len(stream)))
            sx = (w - cell_w * len(stream)) / 2
            y_txt, y_key = 36, 76
            canvas.create_text(sx - 10, y_txt, text=self._L("النص", "Text"), font=AppFonts.MICRO_BOLD, fill=T["TEXT_GRAY"], anchor="e")
            canvas.create_text(sx - 10, y_key, text=self._L("المفتاح", "Key"), font=AppFonts.MICRO_BOLD, fill=T["ACCENT"], anchor="e")
            for idx, (ch, kv, _) in enumerate(stream):
                x0 = sx + idx * cell_w
                is_cur = idx == active_pos
                bg = T["PRIMARY"] if is_cur else T["BG_CARD"]
                ol = "#ffffff" if is_cur else T["BORDER_COLOR"]
                canvas.create_rectangle(x0 + 1, y_txt - 14, x0 + cell_w - 1, y_txt + 14, fill=bg, outline=ol)
                canvas.create_text(x0 + cell_w / 2, y_txt, text=ch if ch.strip() else "␣", font=("Segoe UI", 10, "bold"), fill="#ffffff" if is_cur else T["TEXT_LIGHT"])

                kbg = T["ACCENT"] if is_cur and kv else T["BG_DARK"]
                canvas.create_rectangle(x0 + 1, y_key - 14, x0 + cell_w - 1, y_key + 14, fill=kbg, outline=ol)
                canvas.create_text(x0 + cell_w / 2, y_key, text=kv if kv else "·", font=("Segoe UI", 10, "bold"), fill="#111827" if (is_cur and kv) else T["ACCENT"])

        # Bottom section: Exact Shift Strip (+k on encrypt, -k on decrypt)
        k_shift = d["key_shift"]
        signed_k = k_shift if op == "encrypt" else -k_shift
        plain_idx = d["plain_idx"]
        res_idx = d["res_idx"]

        cell = min(19, max(12, (w - 80) // modulus))
        strip_w = cell * modulus
        ox = (w - strip_w) / 2
        top_y, bot_y = 148, 250

        canvas.create_text(w / 2, 122, text=f"Shift: {signed_k:+d} ({d['key_char']} = {k_shift})  |  {d['mod_label']}", font=AppFonts.CODE_BOLD, fill=T["ACCENT"])
        for i in range(modulus):
            x0 = ox + i * cell
            is_p = is_alpha and i == plain_idx
            canvas.create_rectangle(
                x0, top_y, x0 + cell - 2, top_y + 24,
                fill=T.get("PLAIN_BADGE", "#38bdf8") if is_p else T["BG_CARD"],
                outline="#ffffff" if is_p else T["BORDER_COLOR"],
            )
            canvas.create_text(
                x0 + (cell - 2) / 2, top_y + 12,
                text=alphabet[i],
                font=("Segoe UI", 8, "bold"),
                fill="#082f49" if is_p else T["TEXT_LIGHT"],
            )

            mapped_char = alphabet[(i + signed_k) % modulus]
            canvas.create_rectangle(
                x0, bot_y, x0 + cell - 2, bot_y + 24,
                fill=T["SUCCESS"] if is_p else T["BG_DARK"],
                outline="#ffffff" if is_p else T["BORDER_COLOR"],
            )
            canvas.create_text(
                x0 + (cell - 2) / 2, bot_y + 12,
                text=mapped_char,
                font=("Segoe UI", 8, "bold"),
                fill="#ffffff" if is_p else T["SUCCESS_LIGHT"],
            )

        if is_alpha:
            ax = ox + plain_idx * cell + (cell - 2) / 2
            cur_y = top_y + 26 + (bot_y - top_y - 30) * p
            canvas.create_line(ax, top_y + 26, ax, cur_y, arrow="last", width=3, fill=T["ACCENT"])
            canvas.create_text(w / 2, 298, text=f"{alphabet[plain_idx]} ({plain_idx}) {signed_k:+d}  ->  {alphabet[res_idx]} ({res_idx})", font=AppFonts.CODE_BOLD, fill=T["SUCCESS_LIGHT"])

    def _draw_playfair_grid(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        matrix = d["matrix"]
        rows, cols = len(matrix), len(matrix[0])
        key_cells = set(map(tuple, d.get("key_cells", [])))
        in_cells = [tuple(c) for c in d.get("in_cells", [])]
        out_cells = [tuple(c) for c in d.get("out_cells", [])]
        rule = d.get("rule", "key")
        op = d.get("operation", "encrypt")

        cell = min(46, int((h - 48) // rows))
        gap = 4
        grid_w = cols * (cell + gap) - gap
        grid_h = rows * (cell + gap) - gap
        ox = (w * 0.56 - grid_w) / 2
        oy = (h - grid_h) / 2

        def xy(r: int, c: int):
            return ox + c * (cell + gap), oy + r * (cell + gap)

        for r in range(rows):
            for c in range(cols):
                x, y = xy(r, c)
                fill = T.get("PRIMARY_SUBTLE", T["BG_CARD"]) if (r, c) in key_cells else T["BG_CARD"]
                txt_col = T["TEXT_LIGHT"]
                outline = T["BORDER_COLOR"]
                bw = 1
                if (r, c) in in_cells:
                    fill, txt_col, outline, bw = T.get("PLAIN_BADGE", "#38bdf8"), "#082f49", "#ffffff", 2
                if p >= 0.6 and (r, c) in out_cells:
                    fill, txt_col, outline, bw = T["SUCCESS"], "#ffffff", "#ffffff", 2
                canvas.create_rectangle(x, y, x + cell, y + cell, fill=fill, outline=outline, width=bw)
                canvas.create_text(x + cell / 2, y + cell / 2, text=matrix[r][c], font=("Segoe UI", 13, "bold"), fill=txt_col)

        # Draw arrows between input and output pairs
        if len(in_cells) == 2 and len(out_cells) == 2 and p >= 0.4:
            (r1, c1), (r2, c2) = in_cells
            (nr1, nc1), (nr2, nc2) = out_cells
            if rule == "rect":
                minr, maxr = min(r1, r2), max(r1, r2)
                minc, maxc = min(c1, c2), max(c1, c2)
                rx1, ry1 = xy(minr, minc)
                rx2, ry2 = xy(maxr, maxc)
                canvas.create_rectangle(rx1 - 4, ry1 - 4, rx2 + cell + 4, ry2 + cell + 4, outline=T["ACCENT"], width=2, dash=(5, 3))
            for (sr, sc), (dr, dc) in zip(in_cells, out_cells):
                sx, sy = xy(sr, sc)
                dx, dy = xy(dr, dc)
                cx1, cy1 = sx + cell / 2, sy + cell / 2
                cx2, cy2 = dx + cell / 2, dy + cell / 2
                canvas.create_line(cx1, cy1, cx1 + (cx2 - cx1) * p, cy1 + (cy2 - cy1) * p, arrow="last", width=2, fill=T["ACCENT"])

        # Right panel: rule legend
        px = w * 0.60
        canvas.create_rectangle(px, 28, w - 16, h - 28, fill=T["BG_CARD"], outline=T["BORDER_COLOR"])
        mid_x = (px + w - 16) / 2
        rule_titles = {
            "key": self._L("تكوين الشبكة", "Grid Setup"),
            "prep": self._L("أزواج الحروف", "Digraph Pairs"),
            "row": self._L("نفس الصف (إزاحة أفقية)", "Same Row (Horizontal)"),
            "col": self._L("نفس العمود (إزاحة عمودية)", "Same Column (Vertical)"),
            "rect": self._L("مستطيل (تبادل الأعمدة)", "Rectangle (Swap Cols)"),
        }
        canvas.create_text(mid_x, 66, text=rule_titles.get(rule, rule), font=AppFonts.BODY_BOLD, fill=T["ACCENT"])
        canvas.create_text(mid_x, 102, text=f"{rows} × {cols}  ({op.upper()})", font=AppFonts.CODE_SMALL, fill=T["TEXT_GRAY"])
        if len(in_cells) == 2 and "in_pair" in d:
            a, b = d["in_pair"]
            oa, ob = d["out_pair"]
            canvas.create_text(mid_x, 160, text=f"{a}{b}  →  {oa}{ob}", font=("Segoe UI", 22, "bold"), fill=T["SUCCESS_LIGHT"])
        elif "pairs" in d:
            canvas.create_text(mid_x, 166, text=" ".join(d["pairs"][:6]), font=AppFonts.CODE_BOLD, fill=T["TEXT_LIGHT"])

    def _draw_hill_matrix(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        mat = d["matrix"]
        op = d["operation"]
        in_vec = d.get("in_vec")
        out_vec = d.get("out_vec")
        m_label = "K" if op == "encrypt" else "K⁻¹"
        in_lbl = "P" if op == "encrypt" else "C"
        out_lbl = "C" if op == "encrypt" else "P"

        cy = h * 0.42
        box = 46
        ox = w * 0.16 if in_vec else w * 0.38

        # Key Matrix
        canvas.create_text(ox + box, cy - box - 18, text=m_label, font=AppFonts.CODE_BOLD, fill=T["PRIMARY_LIGHT"])
        for r in range(2):
            for c in range(2):
                x = ox + c * (box + 4)
                y = cy - box + r * (box + 4)
                canvas.create_rectangle(x, y, x + box, y + box, fill=T["PRIMARY_SUBTLE"] if "PRIMARY_SUBTLE" in T else T["BG_CARD"], outline=T["PRIMARY"], width=2)
                canvas.create_text(x + box / 2, y + box / 2, text=str(mat[r][c]), font=AppFonts.CODE_LARGE_BOLD, fill=T["TEXT_WHITE"])

        if in_vec is not None and out_vec is not None:
            vx = ox + 2 * box + 36
            canvas.create_text(vx - 16, cy, text="×", font=("Segoe UI", 20, "bold"), fill=T["ACCENT"])
            canvas.create_text(vx + box / 2, cy - box - 18, text=f"{in_lbl} ({d['in_chars']})", font=AppFonts.CODE_BOLD, fill=T.get("PLAIN_BADGE", "#38bdf8"))
            for r, val in enumerate(in_vec):
                y = cy - box + r * (box + 4)
                canvas.create_rectangle(vx, y, vx + box, y + box, fill=T["BG_CARD"], outline=T.get("PLAIN_BADGE", "#38bdf8"), width=2)
                canvas.create_text(vx + box / 2, y + box / 2, text=str(val), font=AppFonts.CODE_LARGE_BOLD, fill=T.get("PLAIN_BADGE", "#38bdf8"))

            rx = vx + box + 46
            canvas.create_text(rx - 22, cy, text="=", font=("Segoe UI", 22, "bold"), fill=T["ACCENT"])
            canvas.create_text(rx + box / 2, cy - box - 18, text=f"{out_lbl} ({d['out_chars']})", font=AppFonts.CODE_BOLD, fill=T["SUCCESS_LIGHT"])
            for r, val in enumerate(out_vec):
                y = cy - box + r * (box + 4)
                fill_c = T["SUCCESS"] if p >= 0.6 else T["BG_CARD"]
                canvas.create_rectangle(rx, y, rx + box, y + box, fill=fill_c, outline="#ffffff" if p >= 0.6 else T["BORDER_COLOR"], width=2)
                canvas.create_text(rx + box / 2, y + box / 2, text=str(val) if p >= 0.4 else "?", font=AppFonts.CODE_LARGE_BOLD, fill="#ffffff")

            # Dot product details at bottom
            row0_txt = f"({mat[0][0]}·{in_vec[0]} + {mat[0][1]}·{in_vec[1]}) {d['mod_label']} = {out_vec[0]}"
            row1_txt = f"({mat[1][0]}·{in_vec[0]} + {mat[1][1]}·{in_vec[1]}) {d['mod_label']} = {out_vec[1]}"
            canvas.create_text(w / 2, h - 56, text=row0_txt, font=AppFonts.CODE_SMALL_BOLD, fill=T["TEXT_LIGHT"])
            canvas.create_text(w / 2, h - 32, text=row1_txt, font=AppFonts.CODE_SMALL_BOLD, fill=T["TEXT_LIGHT"])
        else:
            canvas.create_text(w / 2, h - 52, text=f"det(K) = {d['det']}   |   det⁻¹ = {d['inv_det']}   |   {d['mod_label']}", font=AppFonts.CODE_BOLD, fill=T["ACCENT"])

    def _draw_dh_flow(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        stage = d.get("stage", "params")
        ax, bx, ny = w * 0.22, w * 0.78, h * 0.36
        nr = 44

        # KAIDO & ALEX nodes
        canvas.create_oval(ax - nr, ny - nr, ax + nr, ny + nr, fill=T.get("PRIMARY_SUBTLE", T["BG_CARD"]), outline=T["PRIMARY_LIGHT"], width=3)
        canvas.create_text(ax, ny - 8, text="KAIDO", font=AppFonts.BODY_BOLD, fill="#ffffff")
        canvas.create_text(ax, ny + 14, text=f"a = {d['a']}", font=AppFonts.CODE_SMALL_BOLD, fill=T["ACCENT"])

        canvas.create_oval(bx - nr, ny - nr, bx + nr, ny + nr, fill="#0c4a6e", outline=T["SECONDARY"], width=3)
        canvas.create_text(bx, ny - 8, text="ALEX", font=AppFonts.BODY_BOLD, fill="#ffffff")
        canvas.create_text(bx, ny + 14, text=f"b = {d['b']}", font=AppFonts.CODE_SMALL_BOLD, fill=T["ACCENT"])

        canvas.create_text(w / 2, 26, text=f"Public Parameters: p = {d['p']},  g = {d['g']}", font=AppFonts.CODE_BOLD, fill=T["TEXT_LIGHT"])

        if stage in ("exchange", "secret", "apply"):
            y1, y2 = ny - 18, ny + 18
            x_end1 = ax + nr + 8 + ((bx - nr - 8) - (ax + nr + 8)) * (p if stage == "exchange" else 1.0)
            x_end2 = bx - nr - 8 - ((bx - nr - 8) - (ax + nr + 8)) * (p if stage == "exchange" else 1.0)
            canvas.create_line(ax + nr + 8, y1, x_end1, y1, arrow="last", width=3, fill=T["PRIMARY_LIGHT"])
            canvas.create_text(w / 2, y1 - 14, text=f"A = g^a mod p = {d['A']}", font=AppFonts.CODE_SMALL_BOLD, fill=T["PRIMARY_LIGHT"])
            canvas.create_line(bx - nr - 8, y2, x_end2, y2, arrow="last", width=3, fill=T["SECONDARY"])
            canvas.create_text(w / 2, y2 + 16, text=f"B = g^b mod p = {d['B']}", font=AppFonts.CODE_SMALL_BOLD, fill=T["SECONDARY"])

        if stage in ("secret", "apply"):
            canvas.create_rectangle(w * 0.24, h * 0.66, w * 0.76, h * 0.88, fill="#064e3b", outline=T["SUCCESS_LIGHT"], width=2)
            canvas.create_text(w / 2, h * 0.77, text=f"\U0001f511 Shared Secret: s = {d['s_kaido']}   |   Shift: {d['signed_shift']:+d}", font=AppFonts.CODE_BOLD, fill="#ffffff")

    def _draw_rsa_power(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        stage = d.get("stage", "power")
        if stage in ("keygen", "keys"):
            boxes = [
                ("p, q", f"{d['p']}, {d['q']}", T.get("PLAIN_BADGE", "#38bdf8")),
                ("n = p×q", str(d["n"]), T["PRIMARY_LIGHT"]),
                ("φ(n)", str(d["phi"]), T["SECONDARY"]),
                ("Public (e,n)", f"({d['e']}, {d['n']})", T["ACCENT"]),
                ("Private (d,n)", f"({d['d']}, {d['n']})", T["SUCCESS_LIGHT"]),
            ]
            bw = min(115, (w - 60) // len(boxes))
            sx = (w - bw * len(boxes)) / 2
            for idx, (lbl, val, col) in enumerate(boxes):
                x0 = sx + idx * bw + 4
                y0 = h * 0.34
                canvas.create_rectangle(x0, y0, x0 + bw - 8, y0 + 82, fill=T["BG_CARD"], outline=col, width=2)
                canvas.create_text(x0 + (bw - 8) / 2, y0 + 24, text=lbl, font=AppFonts.MICRO_BOLD, fill=T["TEXT_GRAY"])
                canvas.create_text(x0 + (bw - 8) / 2, y0 + 54, text=val, font=AppFonts.CODE_SMALL_BOLD, fill=col)
            return

        # Power stage: Input -> Lock/Unlock -> Output (generous boxes so formulas never clip)
        op = d["operation"]
        cy = h * 0.45
        in_x, lock_x, out_x = w * 0.16, w * 0.50, w * 0.84
        half_io = min(84, max(62, int(w * 0.125)))
        half_lk = min(98, max(74, int(w * 0.145)))

        canvas.create_rectangle(in_x - half_io, cy - 40, in_x + half_io, cy + 40, fill=T["BG_CARD"], outline=T.get("PLAIN_BADGE", "#38bdf8"), width=2)
        canvas.create_text(in_x, cy - 10, text=d["in_label"], font=("Segoe UI", 18, "bold"), fill="#ffffff")
        canvas.create_text(in_x, cy + 20, text=f"m = {d['m']}" if op == "encrypt" else f"c = {d['c']}", font=AppFonts.MICRO_BOLD, fill=T.get("PLAIN_BADGE", "#38bdf8"))

        # Arrow 1
        a1_start = in_x + half_io + 6
        a1_end = lock_x - half_lk - 6
        canvas.create_line(a1_start, cy, a1_start + (a1_end - a1_start) * min(1.0, p * 1.4), cy, arrow="last", width=3, fill=T["PRIMARY_LIGHT"])

        # Padlock / Key box
        lock_col = T["PRIMARY"] if op == "encrypt" else T["WARNING"]
        canvas.create_rectangle(lock_x - half_lk, cy - 36, lock_x + half_lk, cy + 38, fill=lock_col, outline="#ffffff", width=2)
        canvas.create_text(lock_x, cy - 10, text="\U0001f512" if op == "encrypt" else "\U0001f513", font=("Segoe UI", 20))
        canvas.create_text(lock_x, cy + 21, text=f"{d['exp_name']}={d['exp']}, n={d['n']}", font=AppFonts.MICRO_BOLD, fill="#ffffff")

        # Arrow 2
        if p >= 0.4:
            p2 = (p - 0.4) / 0.6
            a2_start = lock_x + half_lk + 6
            a2_end = out_x - half_io - 6
            canvas.create_line(a2_start, cy, a2_start + (a2_end - a2_start) * p2, cy, arrow="last", width=3, fill=T["SUCCESS_LIGHT"])

        out_val = str(d["c"]) if op == "encrypt" else d.get("out_char", str(d["m"]))
        out_sub = "c = m^e mod n" if op == "encrypt" else f"m = {d['m']}"
        canvas.create_rectangle(out_x - half_io, cy - 40, out_x + half_io, cy + 40, fill=T["BG_CARD"], outline=T["SUCCESS_LIGHT"] if p >= 0.8 else T["BORDER_COLOR"], width=2)
        canvas.create_text(out_x, cy - 10, text=out_val if p >= 0.6 else "…", font=("Segoe UI", 18, "bold"), fill=T["SUCCESS_LIGHT"])
        canvas.create_text(out_x, cy + 20, text=out_sub, font=AppFonts.MICRO_BOLD, fill=T["TEXT_GRAY"])

        formula_txt = f"{d['m']}^{d['e']} mod {d['n']} = {d['c']}" if op == "encrypt" else f"{d['c']}^{d['d']} mod {d['n']} = {d['m']}"
        canvas.create_text(w / 2, h - 42, text=formula_txt, font=AppFonts.CODE_BOLD, fill=T["ACCENT"])

    def _draw_sdes_round(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        stage = d.get("stage", "round")
        if stage == "keygen":
            rows = [
                ("10-bit Key", d["key"], T.get("PLAIN_BADGE", "#38bdf8")),
                ("P10", d["p10"], T["PRIMARY_LIGHT"]),
                ("Subkey K1", d["K1"], T["ACCENT"]),
                ("Subkey K2", d["K2"], T["SUCCESS_LIGHT"]),
            ]
            for i, (lbl, val, col) in enumerate(rows):
                y = 58 + i * 62
                canvas.create_rectangle(44, y - 20, w - 44, y + 20, fill=T["BG_CARD"], outline=col, width=2)
                canvas.create_text(64, y, text=lbl, font=AppFonts.CODE_BOLD, fill=T["TEXT_GRAY"], anchor="w")
                canvas.create_text(w - 64, y, text=val, font=AppFonts.CODE_LARGE_BOLD, fill=col, anchor="e")
            return
        if stage == "ip":
            canvas.create_text(w / 2, 56, text=f"Input Block: {d['pt']}", font=AppFonts.CODE_LARGE_BOLD, fill=T.get("PLAIN_BADGE", "#38bdf8"))
            canvas.create_line(w / 2, 78, w / 2, 128, arrow="last", width=3, fill=T["PRIMARY_LIGHT"])
            canvas.create_rectangle(w * 0.25, 134, w * 0.75, 182, fill=T["BG_CARD"], outline=T["PRIMARY"], width=2)
            canvas.create_text(w / 2, 158, text=f"IP = {d['block']}", font=AppFonts.CODE_LARGE_BOLD, fill="#ffffff")
            canvas.create_rectangle(w * 0.16, 224, w * 0.46, 276, fill=T["BG_CARD"], outline=T["ACCENT"], width=2)
            canvas.create_text(w * 0.31, 250, text=f"L0 = {d['L']}", font=AppFonts.CODE_BOLD, fill=T["ACCENT"])
            canvas.create_rectangle(w * 0.54, 224, w * 0.84, 276, fill=T["BG_CARD"], outline=T["SUCCESS_LIGHT"], width=2)
            canvas.create_text(w * 0.69, 250, text=f"R0 = {d['R']}", font=AppFonts.CODE_BOLD, fill=T["SUCCESS_LIGHT"])
            return

        # Feistel Round Block Diagram
        rn = d["round_num"]
        sk_lbl = d["subkey_label"]
        lx, rx = w * 0.24, w * 0.74
        canvas.create_rectangle(lx - 72, 22, lx + 72, 60, fill=T["BG_CARD"], outline=T.get("PLAIN_BADGE", "#38bdf8"), width=2)
        canvas.create_text(lx, 41, text=f"L{rn - 1}: {d['L_in']}", font=AppFonts.CODE_BOLD, fill=T.get("PLAIN_BADGE", "#38bdf8"))

        canvas.create_rectangle(rx - 72, 22, rx + 72, 60, fill=T["BG_CARD"], outline=T["SECONDARY"], width=2)
        canvas.create_text(rx, 41, text=f"R{rn - 1}: {d['R_in']}", font=AppFonts.CODE_BOLD, fill=T["SECONDARY"])

        # F-box pipeline
        canvas.create_rectangle(rx - 108, 92, rx + 108, 220, fill=T["BG_DARK"], outline=T["ACCENT"], width=2)
        canvas.create_text(rx, 110, text=f"F(R{rn - 1}, {sk_lbl})", font=AppFonts.CODE_BOLD, fill=T["ACCENT"])
        canvas.create_text(rx, 136, text=f"EP: {d['ep']}", font=AppFonts.CODE_SMALL, fill=T["TEXT_LIGHT"])
        canvas.create_text(rx, 158, text=f"⊕{sk_lbl}: {d['xored']}", font=AppFonts.CODE_SMALL, fill=T["PRIMARY_LIGHT"])
        canvas.create_text(rx, 180, text=f"S0={d['s0']}  S1={d['s1']}", font=AppFonts.CODE_SMALL, fill=T["TEXT_LIGHT"])
        canvas.create_text(rx, 202, text=f"P4 -> F = {d['f_out']}", font=AppFonts.CODE_SMALL_BOLD, fill=T["SUCCESS_LIGHT"])

        # XOR circle
        xor_y = 242
        canvas.create_oval(lx - 18, xor_y - 18, lx + 18, xor_y + 18, fill=T["PRIMARY"], outline="#ffffff", width=2)
        canvas.create_text(lx, xor_y, text="⊕", font=("Segoe UI", 16, "bold"), fill="#ffffff")
        canvas.create_line(lx, 62, lx, xor_y - 20, arrow="last", width=2, fill=T.get("PLAIN_BADGE", "#38bdf8"))
        canvas.create_line(rx - 108, 202, lx + 20, xor_y, arrow="last", width=2, fill=T["ACCENT"])

        # Output halves
        canvas.create_rectangle(lx - 72, 278, lx + 72, 314, fill=T["BG_CARD"], outline=T["SUCCESS_LIGHT"], width=2)
        canvas.create_text(lx, 296, text=f"R{rn}: {d['R_out']}", font=AppFonts.CODE_BOLD, fill=T["SUCCESS_LIGHT"])
        canvas.create_rectangle(rx - 72, 278, rx + 72, 314, fill=T["BG_CARD"], outline=T["PRIMARY_LIGHT"], width=2)
        canvas.create_text(rx, 296, text=f"L{rn}: {d['L_out']}", font=AppFonts.CODE_BOLD, fill=T["PRIMARY_LIGHT"])

    def _draw_des_round(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        stage = d.get("stage", "round")
        if stage == "keygen":
            canvas.create_text(w / 2, 70, text="64-bit Master Key -> PC-1 (56 bits) -> 16 Rounds PC-2 (48 bits)", font=AppFonts.CODE_BOLD, fill=T["ACCENT"])
            canvas.create_rectangle(40, 115, w - 40, 175, fill=T["BG_CARD"], outline=T["PRIMARY"], width=2)
            canvas.create_text(w / 2, 145, text=f"Key (Hex): 0x{int(d['key'], 2):016X}", font=AppFonts.CODE_LARGE_BOLD, fill=T["TEXT_WHITE"])
            canvas.create_rectangle(40, 200, w - 40, 260, fill=T["BG_CARD"], outline=T["SUCCESS_LIGHT"], width=2)
            canvas.create_text(w / 2, 230, text=f"First Round Subkey ({d['first_lbl']}): 0x{int(d['first_k'], 2):012X}", font=AppFonts.CODE_BOLD, fill=T["SUCCESS_LIGHT"])
            return
        if stage == "ip":
            canvas.create_rectangle(40, 56, w - 40, 118, fill=T["BG_CARD"], outline=T["PRIMARY"], width=2)
            canvas.create_text(w / 2, 87, text=f"IP(Block) = 0x{int(d['ip_block'], 2):016X}", font=AppFonts.CODE_LARGE_BOLD, fill="#ffffff")
            canvas.create_rectangle(40, 172, w * 0.47, 248, fill=T["BG_CARD"], outline=T["ACCENT"], width=2)
            canvas.create_text(w * 0.27, 210, text=f"L0 = 0x{int(d['L'], 2):08X}", font=AppFonts.CODE_BOLD, fill=T["ACCENT"])
            canvas.create_rectangle(w * 0.53, 172, w - 40, 248, fill=T["BG_CARD"], outline=T["SUCCESS_LIGHT"], width=2)
            canvas.create_text(w * 0.73, 210, text=f"R0 = 0x{int(d['R'], 2):08X}", font=AppFonts.CODE_BOLD, fill=T["SUCCESS_LIGHT"])
            return

        rn = d["round_num"]
        sk_lbl = d["subkey_label"]
        lx, rx = w * 0.25, w * 0.73
        canvas.create_rectangle(lx - 86, 22, lx + 86, 60, fill=T["BG_CARD"], outline=T.get("PLAIN_BADGE", "#38bdf8"), width=2)
        canvas.create_text(lx, 41, text=f"L{rn - 1}: {int(d['L_in'], 2):08X}", font=AppFonts.CODE_BOLD, fill=T.get("PLAIN_BADGE", "#38bdf8"))

        canvas.create_rectangle(rx - 86, 22, rx + 86, 60, fill=T["BG_CARD"], outline=T["SECONDARY"], width=2)
        canvas.create_text(rx, 41, text=f"R{rn - 1}: {int(d['R_in'], 2):08X}", font=AppFonts.CODE_BOLD, fill=T["SECONDARY"])

        canvas.create_rectangle(rx - 122, 90, rx + 122, 222, fill=T["BG_DARK"], outline=T["ACCENT"], width=2)
        canvas.create_text(rx, 110, text=f"Feistel Round {rn}/16  ({sk_lbl})", font=AppFonts.CODE_BOLD, fill=T["ACCENT"])
        canvas.create_text(rx, 136, text=f"E(R): 0x{int(d['expanded'], 2):012X}", font=AppFonts.CODE_SMALL, fill=T["TEXT_LIGHT"])
        canvas.create_text(rx, 158, text=f"⊕{sk_lbl}: 0x{int(d['xored'], 2):012X}", font=AppFonts.CODE_SMALL, fill=T["PRIMARY_LIGHT"])
        canvas.create_text(rx, 180, text=f"8 S-Boxes: 0x{int(d['sboxed'], 2):08X}", font=AppFonts.CODE_SMALL, fill=T["TEXT_LIGHT"])
        canvas.create_text(rx, 202, text=f"P -> F: 0x{int(d['f_out'], 2):08X}", font=AppFonts.CODE_SMALL_BOLD, fill=T["SUCCESS_LIGHT"])

        xor_y = 242
        canvas.create_oval(lx - 18, xor_y - 18, lx + 18, xor_y + 18, fill=T["PRIMARY"], outline="#ffffff", width=2)
        canvas.create_text(lx, xor_y, text="⊕", font=("Segoe UI", 16, "bold"), fill="#ffffff")
        canvas.create_line(lx, 62, lx, xor_y - 20, arrow="last", width=2, fill=T.get("PLAIN_BADGE", "#38bdf8"))
        canvas.create_line(rx - 122, 202, lx + 20, xor_y, arrow="last", width=2, fill=T["ACCENT"])

        canvas.create_rectangle(lx - 86, 278, lx + 86, 314, fill=T["BG_CARD"], outline=T["SUCCESS_LIGHT"], width=2)
        canvas.create_text(lx, 296, text=f"R{rn}: {int(d['R_out'], 2):08X}", font=AppFonts.CODE_BOLD, fill=T["SUCCESS_LIGHT"])
        canvas.create_rectangle(rx - 86, 278, rx + 86, 314, fill=T["BG_CARD"], outline=T["PRIMARY_LIGHT"], width=2)
        canvas.create_text(rx, 296, text=f"L{rn}: {int(d['L_out'], 2):08X}", font=AppFonts.CODE_BOLD, fill=T["PRIMARY_LIGHT"])

    def _draw_summary_stage(self, canvas: tk.Canvas, w: int, h: int, d: dict, p: float):
        T = self._T
        def _trunc(s: str) -> str:
            return s if len(s) <= 42 else s[:42] + "…"
        cards = [
            (self._L("النص الأصلي", "Original Input"), _trunc(d.get("original", "")), T.get("PLAIN_BADGE", "#38bdf8")),
            (self._L("النص المُجهّز", "Prepared Input"), _trunc(d.get("prepared", "")), T["ACCENT"]),
            (self._L("النتيجة النهائية المُتحقّقة", "Verified Final Output"), _trunc(d.get("final", "")), T["SUCCESS_LIGHT"]),
        ]
        for idx, (lbl, val, col) in enumerate(cards):
            y = 66 + idx * 86
            canvas.create_rectangle(36, y - 28, w - 36, y + 28, fill=T["BG_CARD"], outline=col, width=2)
            canvas.create_text(54, y - 10, text=lbl, font=AppFonts.MICRO_BOLD, fill=T["TEXT_GRAY"], anchor="w")
            canvas.create_text(54, y + 12, text=val or "—", font=AppFonts.CODE_BOLD, fill=col, anchor="w")
