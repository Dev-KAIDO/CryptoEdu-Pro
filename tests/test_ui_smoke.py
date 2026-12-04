import os
import time
import unittest

from core.registry import algorithm_names


@unittest.skipUnless(os.environ.get("DISPLAY"), "UI smoke tests require a display (use xvfb-run on CI)")
class TestCryptoAppSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from main import CryptoApp

        cls.app = CryptoApp()

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "app", None) is not None:
            cls.app.on_closing()

    def pump_worker(self):
        deadline = time.monotonic() + 5
        while self.app._crypto_busy and time.monotonic() < deadline:
            self.app.update()
            time.sleep(0.005)
        self.assertFalse(self.app._crypto_busy, "crypto worker did not finish within five seconds")

    def wait_analysis_ready(self):
        deadline = time.monotonic() + 2
        while not getattr(self.app, "_analysis_ready", False) and time.monotonic() < deadline:
            self.app.update()
            time.sleep(0.01)
        self.assertTrue(getattr(self.app, "_analysis_ready", False), "analysis did not become ready")

    def test_navigation_language_and_themes(self):
        for theme in self.app.THEME_NAMES:
            self.app.change_theme(theme)
            self.app.update()
            self.assertEqual(self.app.theme_menu.get(), theme)
        for language in ("AR", "EN"):
            self.app.change_language(language)
            self.app.change_cipher("Caesar")
            self.app.update()
            self.assertTrue(self.app.sidebar.winfo_exists())
            self.assertTrue(self.app.input_box.winfo_exists())
            self.assertTrue(self.app.code_display.winfo_exists())

    def test_all_ciphers_quick_test_and_interactive_analysis(self):
        self.app.change_language("EN")
        for cipher in algorithm_names():
            with self.subTest(cipher=cipher):
                self.app.change_cipher(cipher)
                self.app._quick_test()
                self.pump_worker()
                self.assertTrue(self.app.output_box.get("1.0", "end-1c"))
                self.wait_analysis_ready()

                self.app._open_analysis_page()
                self.app.update()
                self.assertIsNotNone(self.app._analysis_report)
                total_steps = len(self.app._analysis_report.steps)
                self.assertGreaterEqual(total_steps, 3)

                self.app._analysis_next_step()
                self.app.update()
                self.assertEqual(self.app._analysis_step_idx, 1)

                self.app._analysis_prev_step()
                self.app.update()
                self.assertEqual(self.app._analysis_step_idx, 0)

                self.app._analysis_end()
                self.app.update()
                self.assertEqual(self.app._analysis_step_idx, total_steps - 1)

                self.app._close_analysis_page()
                self.app.update()

    def test_code_view_and_no_duplicate_line_numbers(self):
        self.app.change_cipher("Caesar")
        self.app._switch_tab("code")
        self.app.update_code_content()
        deadline = time.monotonic() + 1.0
        while not self.app.line_numbers.get("1.0", "end-1c").strip() and time.monotonic() < deadline:
            self.app.update()
            time.sleep(0.01)
        code_txt = self.app.code_display.get("1.0", "end-1c")
        self.assertTrue(code_txt)
        self.assertNotIn("1 \u2502", code_txt)
        self.assertTrue(self.app.line_numbers.get("1.0", "end-1c").strip())
        self.app._switch_tab("crypto")

    def test_glass_dropdowns_open_select_and_rtl(self):
        self.app.change_language("AR")
        self.app.theme_menu._open_popup()
        self.app.update()
        self.assertTrue(self.app.theme_menu._is_open)
        self.app.theme_menu._choose("Ocean")
        self.app.update()
        self.assertFalse(self.app.theme_menu._is_open)
        self.assertEqual(self.app.current_theme_name, "Ocean")
        self.assertEqual(self.app.theme_menu.get(), "Ocean")

        self.app.cipher_menu._open_popup()
        self.app.update()
        self.assertTrue(self.app.cipher_menu._is_open)
        self.app.cipher_menu._choose(self.app._cipher_display("RSA"))
        self.app.update()
        self.assertEqual(self.app.current_cipher, "RSA")
        self.app.change_language("EN")
        self.assertEqual(self.app.cipher_menu.get(), self.app._cipher_display("RSA"))
        self.app.change_theme("Midnight")
        self.assertEqual(self.app.theme_menu.get(), "Midnight")

    def test_tab_stacking_and_analysis_layout_bounds(self):
        from core.textutils import fix_bidi

        content = self.app.tab_code.master
        self.app._switch_tab("crypto")
        self.app.update()
        order_crypto = list(content.tk.splitlist(content.tk.call("winfo", "children", content._w)))
        self.assertEqual(order_crypto[-1], self.app.tab_crypto_page._w)

        self.app._switch_tab("code")
        self.app.update()
        order_code = list(content.tk.splitlist(content.tk.call("winfo", "children", content._w)))
        self.assertEqual(order_code[-1], self.app.tab_code._w)

        self.app._switch_tab("crypto")
        self.app.update()

        # Verify timeline never gets clipped vertically in multi-line Arabic analysis views
        self.app.geometry("1280x780+30+30")
        self.app.change_language("AR")
        self.app.change_cipher("DiffieHellman")
        self.app._quick_test()
        self.pump_worker()
        self.wait_analysis_ready()
        self.app._open_analysis_page()
        self.app.update()
        self.assertGreaterEqual(self.app._timeline_canvas.winfo_height(), 40)
        tl_bottom = self.app._timeline_card.winfo_y() + self.app._timeline_card.winfo_height()
        self.assertLessEqual(tl_bottom, self.app.analysis_content.winfo_height() + 4)
        self.app._close_analysis_page()
        self.app.update()

        sample = fix_bidi("تحويل الحرف «L» (x=11) مع (ASCII A):")
        self.assertTrue(sample.startswith("\u200f") and sample.endswith("\u200f"))
        for bad in ("\u2066", "\u2067", "\u2069"):
            self.assertNotIn(bad, sample)

    def test_brand_and_window_icons_loaded(self):
        import os
        from ui.app_icon import load_brand_ctk_image, resource_path

        self.assertTrue(os.path.exists(resource_path("cryptoedu.ico")))
        self.assertTrue(os.path.exists(resource_path(os.path.join("docs", "cryptoedu-icon.png"))))
        self.assertIsNotNone(load_brand_ctk_image((42, 42)))
        self.assertTrue(getattr(self.app, "_brand_has_image", False))
        self.assertTrue(getattr(self.app, "_header_has_image", False))
        self.assertIsNotNone(getattr(self.app, "_app_icon_photo", None))


if __name__ == "__main__":
    unittest.main()
