import unittest

from core.analyzer import CryptoAnalyzer
from core.registry import algorithm_names, key_defaults
from core.service import CryptoOperationService


class TestCryptoAnalyzer(unittest.TestCase):
    def test_all_nine_ciphers_encrypt_and_decrypt_parity(self):
        cases = [
            ("Caesar", "HELLO WORLD!", ["3", "", "", ""]),
            ("Affine", "HELLO WORLD", ["7", "10", "", ""]),
            ("Vigenere", "ATTACK AT DAWN!", ["LEMON", "", "", ""]),
            ("Playfair", "INSTRUMENT", ["MONARCHY", "", "", ""]),
            ("Hill", "HELP", ["HILL", "", "", ""]),
            ("DiffieHellman", "HELLO", ["23", "5", "6", "15"]),
            ("RSA", "HI", ["61", "53", "17", ""]),
            ("SDES", "10101101", ["1010110011", "", "", ""]),
            (
                "DES",
                "0000000100100011010001010110011110001001101010111100110111101111",
                ["0001001100110100010101110111100110011011101111001101111111110001", "", "", ""],
            ),
        ]
        self.assertEqual({c[0] for c in cases}, set(algorithm_names()))

        for cipher, plaintext, keys in cases:
            for lang in ("AR", "EN"):
                with self.subTest(cipher=cipher, lang=lang):
                    enc_expected = CryptoOperationService.execute(cipher, plaintext, keys, "encrypt", lang)
                    enc_report = CryptoAnalyzer.analyze(cipher, plaintext, keys, "encrypt", lang)
                    self.assertEqual(enc_report.final_output, enc_expected)
                    self.assertEqual(enc_report.steps[-1].intermediate, enc_expected)
                    self.assertGreaterEqual(len(enc_report.steps), 3)

                    dec_expected = CryptoOperationService.execute(cipher, enc_expected, keys, "decrypt", lang)
                    dec_report = CryptoAnalyzer.analyze(cipher, enc_expected, keys, "decrypt", lang)
                    self.assertEqual(dec_report.final_output, dec_expected)
                    self.assertEqual(dec_report.steps[-1].intermediate, dec_expected)
                    self.assertEqual(dec_report.operation, "decrypt")

    def test_arabic_classical_analysis_normalizes_and_matches_service(self):
        ar_cases = [
            ("Caesar", "أهلا وسهلا 123", ["3"]),
            ("Affine", "قوة كلمة", ["3", "10"]),
            ("Vigenere", "أهلا بالعالم", ["شمس"]),
            ("Playfair", "محمد", ["سلام"]),
            ("Hill", "ابتث", ["3,2,5,7"]),
        ]
        for cipher, text, keys in ar_cases:
            with self.subTest(cipher=cipher):
                enc = CryptoOperationService.execute(cipher, text, keys, "encrypt", "AR")
                rep_enc = CryptoAnalyzer.analyze(cipher, text, keys, "encrypt", "AR")
                self.assertEqual(rep_enc.alphabet_mode, "AR")
                self.assertEqual(rep_enc.final_output, enc)

                dec = CryptoOperationService.execute(cipher, enc, keys, "decrypt", "AR")
                rep_dec = CryptoAnalyzer.analyze(cipher, enc, keys, "decrypt", "AR")
                self.assertEqual(rep_dec.final_output, dec)

    def test_decryption_steps_reflect_true_mathematical_direction(self):
        # Vigenere decrypt uses subtraction
        vig_enc = CryptoOperationService.execute("Vigenere", "HELLO", ["KEY"], "encrypt")
        vig_dec_rep = CryptoAnalyzer.analyze("Vigenere", vig_enc, ["KEY"], "decrypt", "EN")
        transform_steps = [s for s in vig_dec_rep.steps if s.phase == "transform"]
        self.assertEqual(transform_steps[0].visual_data["operation"], "decrypt")
        self.assertIn("-", transform_steps[0].formula)

        # Affine decrypt uses m^-1
        aff_enc = CryptoOperationService.execute("Affine", "HELLO", ["7", "10"], "encrypt")
        aff_dec_rep = CryptoAnalyzer.analyze("Affine", aff_enc, ["7", "10"], "decrypt", "EN")
        aff_t = [s for s in aff_dec_rep.steps if s.phase == "transform"]
        self.assertEqual(aff_t[0].visual_data["inv_m"], 15)
        self.assertIn("15 *", aff_t[0].formula)

        # S-DES decrypt uses K2 in Round 1 and K1 in Round 2
        sdes_dec_rep = CryptoAnalyzer.analyze("SDES", "00111100", ["1010110011"], "decrypt", "EN")
        sdes_rounds = [s for s in sdes_dec_rep.steps if s.phase == "round"]
        self.assertEqual(len(sdes_rounds), 2)
        self.assertEqual(sdes_rounds[0].visual_data["subkey_label"], "K2")
        self.assertEqual(sdes_rounds[1].visual_data["subkey_label"], "K1")

        # DES decrypt uses K16 in Round 1 and K1 in Round 16
        des_key = key_defaults("DES")[0]
        des_ct = "1000010111101000000100110101010000001111000010101011010000000101"
        des_dec_rep = CryptoAnalyzer.analyze("DES", des_ct, [des_key], "decrypt", "EN")
        des_rounds = [s for s in des_dec_rep.steps if s.phase == "round"]
        self.assertEqual(len(des_rounds), 16)
        self.assertEqual(des_rounds[0].visual_data["subkey_label"], "K16")
        self.assertEqual(des_rounds[15].visual_data["subkey_label"], "K1")

        # RSA decrypt uses private exponent d
        rsa_ct = CryptoOperationService.execute("RSA", "HI", ["61", "53", "17"], "encrypt")
        rsa_dec_rep = CryptoAnalyzer.analyze("RSA", rsa_ct, ["61", "53", "17"], "decrypt", "EN")
        rsa_t = [s for s in rsa_dec_rep.steps if s.phase == "transform"]
        self.assertEqual(rsa_t[0].visual_data["exp_name"], "d")
        self.assertEqual(rsa_t[0].visual_data["exp"], 2753)

        # Diffie-Hellman decrypt applies negative shift
        dh_ct = CryptoOperationService.execute("DiffieHellman", "HELLO", ["23", "5", "6", "15"], "encrypt")
        dh_dec_rep = CryptoAnalyzer.analyze("DiffieHellman", dh_ct, ["23", "5", "6", "15"], "decrypt", "EN")
        self.assertEqual(dh_dec_rep.final_output, "HELLO")
        dh_t = [s for s in dh_dec_rep.steps if s.phase == "transform"][0]
        self.assertLess(dh_t.visual_data["signed_shift"], 0)

    def test_hill_non_invertible_matrix_raises_clean_value_error_on_decrypt(self):
        with self.assertRaises(ValueError):
            CryptoAnalyzer.analyze("Hill", "AB", ["2,4,6,8"], "decrypt", "EN")


if __name__ == "__main__":
    unittest.main()
