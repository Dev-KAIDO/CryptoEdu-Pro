"""Pure-Python execution trace analyzer for CryptoEdu Pro.

Generates mathematically verified, step-by-step educational traces for all
9 supported algorithms in both Arabic (AR) and English (EN) and for both
``encrypt`` and ``decrypt`` operations.

Zero GUI dependencies: every calculation delegates to or mirrors
:mod:`core.algorithms` and :mod:`core.service`, ensuring the Analysis view
never diverges from actual cryptographic output.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any

from .algorithms import CryptoCore
from .alphabet import (
    ARABIC_ALPHABET,
    ARABIC_INDEX,
    LATIN_ALPHABET,
    LATIN_INDEX,
    is_arabic_text,
    normalize_arabic,
)
from .registry import get_algorithm
from .service import CryptoOperationService


@dataclass(frozen=True)
class AnalysisStep:
    """One discrete educational step in an algorithm's execution trace."""

    index: int
    phase: str  # "prep" | "key" | "exchange" | "transform" | "round" | "output"
    title: str
    explanation: str
    formula: str
    input_focus: str
    output_focus: str
    intermediate: str
    visual_kind: str
    visual_data: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AnalysisReport:
    """Complete verified trace for one cryptographic operation."""

    cipher: str
    operation: str
    lang: str
    alphabet_mode: str  # "EN" | "AR" | "BIN" | "NUM"
    original_text: str
    prepared_text: str
    final_output: str
    key_summary: tuple[tuple[str, str], ...]
    overview: str
    steps: tuple[AnalysisStep, ...]
    truncated: bool = False
    total_items: int = 0


def _t(lang: str, ar: str, en: str) -> str:
    return ar if lang == "AR" else en


def _alphabet_info(text: str) -> tuple[str, str, dict[str, int], int, str]:
    if is_arabic_text(text):
        return "AR", ARABIC_ALPHABET, ARABIC_INDEX, 28, "mod 28"
    return "EN", LATIN_ALPHABET, LATIN_INDEX, 26, "mod 26"


def _parse_keys(cipher: str, raw_keys: tuple[str, ...] | list[str]) -> list[Any]:
    spec = get_algorithm(cipher)
    key_values = tuple(raw_keys)
    parsed: list[Any] = []
    for index, fld in enumerate(spec.key_fields):
        if fld.kind == "int":
            val = (
                CryptoOperationService._bounded_int_key(key_values, index, fld.name)
                if fld.bounded
                else CryptoOperationService._int_key(key_values, index, fld.name)
            )
        else:
            val = CryptoOperationService._key(key_values, index, fld.name)
        parsed.append(val)
    return parsed


class CryptoAnalyzer:
    """Produces exact, verifiable :class:`AnalysisReport` instances."""

    MAX_CHAR_STEPS = 24
    MAX_PAIR_STEPS = 16
    MAX_RSA_STEPS = 12

    @classmethod
    def analyze(
        cls,
        cipher: str,
        text: str,
        keys: tuple[str, ...] | list[str],
        operation: str,
        lang: str = "AR",
    ) -> AnalysisReport:
        spec = get_algorithm(cipher)
        if operation not in CryptoOperationService.SUPPORTED_OPERATIONS:
            raise ValueError(f"Operation not implemented: {operation}")
        if lang not in ("AR", "EN"):
            lang = "AR"

        final_output = CryptoOperationService.execute(cipher, text, keys, operation, lang)
        parsed_keys = _parse_keys(cipher, keys)
        clean_text = text.strip().replace(" ", "") if spec.normalize_binary else text

        builder = getattr(cls, f"_trace_{spec.method_prefix}")
        return builder(clean_text, parsed_keys, operation, lang, final_output)

    # ------------------------------------------------------------------
    # 1. Caesar Cipher
    # ------------------------------------------------------------------
    @classmethod
    def _trace_caesar(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        key = int(keys[0])
        shift = key if op == "encrypt" else -key
        mode, normalized = CryptoCore._prepare_text(text)
        alpha_mode, alphabet, index_map, modulus, mod_label = _alphabet_info(normalized)

        working = normalized if mode == "AR" else normalized.upper()
        steps: list[AnalysisStep] = []

        prep_note = (
            _t(
                lang,
                f"تم اكتشاف الأبجدية العربية ({modulus} حرفًا) وتوحيد المتغيرات الإملائية (أ/إ/آ→ا، ة→ه، ى→ي).",
                f"Detected Arabic alphabet ({modulus} letters) and normalized variants (أ/إ/آ→ا, ة→ه, ى→ي).",
            )
            if mode == "AR"
            else _t(
                lang,
                f"تم اكتشاف الأبجدية اللاتينية ({modulus} حرفًا) وتوحيد الحروف إلى أحرف كبيرة.",
                f"Detected Latin alphabet ({modulus} letters) and uppercased letters.",
            )
        )
        steps.append(
            AnalysisStep(
                index=1,
                phase="prep",
                title=_t(lang, "تجهيز النص وتحديد الإزاحة", "Input Preparation & Shift"),
                explanation=prep_note
                + " "
                + _t(
                    lang,
                    f"مقدار الإزاحة الفعلي {'للأمام' if shift >= 0 else 'للخلف'}: {shift:+d} ({mod_label}).",
                    f"Effective shift {'forward' if shift >= 0 else 'backward'}: {shift:+d} ({mod_label}).",
                ),
                formula=f"{'E(x) = (x + ' + str(key) + ')' if op == 'encrypt' else 'D(y) = (y - ' + str(key) + ')'} {mod_label}",
                input_focus=text[:30],
                output_focus=working[:30],
                intermediate="",
                visual_kind="caesar_wheel",
                visual_data={
                    "alphabet": alphabet,
                    "modulus": modulus,
                    "mod_label": mod_label,
                    "plain_idx": 0,
                    "res_idx": shift % modulus,
                    "shift": shift,
                    "is_alpha": True,
                    "char": alphabet[0],
                    "out_char": alphabet[shift % modulus],
                    "operation": op,
                },
            )
        )

        shown = working[: cls.MAX_CHAR_STEPS]
        truncated = len(working) > cls.MAX_CHAR_STEPS
        running = []
        for idx, ch in enumerate(shown, start=1):
            p_idx = index_map.get(ch)
            if p_idx is not None:
                c_idx = (p_idx + shift) % modulus
                out_ch = alphabet[c_idx]
                running.append(out_ch)
                formula = f"({p_idx} {'+' if shift >= 0 else '-'} {abs(shift)}) {mod_label} = {c_idx}  [{ch} -> {out_ch}]"
                expl = _t(
                    lang,
                    f"الحرف «{ch}» ترتيبه {p_idx} في الأبجدية؛ بعد الإزاحة بمقدار {shift:+d} يصبح ترتيبه {c_idx} أي «{out_ch}».",
                    f"Letter '{ch}' is at index {p_idx}; shifting by {shift:+d} wraps to index {c_idx} ('{out_ch}').",
                )
            else:
                c_idx = 0
                out_ch = ch
                running.append(out_ch)
                formula = f"'{ch}' -> '{ch}' (pass-through)"
                expl = _t(
                    lang,
                    f"الرمز «{ch if ch.strip() else 'مسافة'}» ليس ضمن أبجدية التشفير، لذا يمر كما هو دون تغيير.",
                    f"Symbol '{ch if ch.strip() else 'space'}' is outside the cipher alphabet, so it passes through unchanged.",
                )
            steps.append(
                AnalysisStep(
                    index=len(steps) + 1,
                    phase="transform",
                    title=_t(lang, f"الحرف {idx}: {ch} → {out_ch}", f"Letter {idx}: {ch} -> {out_ch}"),
                    explanation=expl,
                    formula=formula,
                    input_focus=ch,
                    output_focus=out_ch,
                    intermediate="".join(running),
                    visual_kind="caesar_wheel",
                    visual_data={
                        "alphabet": alphabet,
                        "modulus": modulus,
                        "mod_label": mod_label,
                        "plain_idx": p_idx if p_idx is not None else 0,
                        "res_idx": c_idx,
                        "shift": shift,
                        "is_alpha": p_idx is not None,
                        "char": ch,
                        "out_char": out_ch,
                        "operation": op,
                    },
                )
            )

        steps.append(
            AnalysisStep(
                index=len(steps) + 1,
                phase="output",
                title=_t(lang, "النتيجة النهائية", "Final Output"),
                explanation=_t(
                    lang,
                    f"اكتمل تحويل جميع الأحرف ({len(working)}) لإنتاج النص النهائي.",
                    f"Completed shifting all {len(working)} character(s) to produce the final output.",
                ),
                formula=f"len={len(working)}, key={key}, {mod_label}",
                input_focus=working,
                output_focus=final_output,
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": text, "prepared": working, "final": final_output},
            )
        )

        return AnalysisReport(
            cipher="Caesar",
            operation=op,
            lang=lang,
            alphabet_mode=alpha_mode,
            original_text=text,
            prepared_text=working,
            final_output=final_output,
            key_summary=(
                (_t(lang, "المفتاح K", "Key K"), str(key)),
                (_t(lang, "الإزاحة", "Shift"), f"{shift:+d}"),
                (_t(lang, "الأبجدية", "Modulus"), f"{modulus} ({alpha_mode})"),
            ),
            overview=_t(
                lang,
                f"إزاحة كل حرف بمقدار ثابت ({shift:+d}) على دائرة الأبجدية ({modulus} حرفًا).",
                f"Shifts every alphabetic character by a fixed offset ({shift:+d}) around the {modulus}-letter ring.",
            ),
            steps=tuple(steps),
            truncated=truncated,
            total_items=len(working),
        )

    # ------------------------------------------------------------------
    # 2. Affine Cipher
    # ------------------------------------------------------------------
    @classmethod
    def _trace_affine(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        m, k = int(keys[0]), int(keys[1])
        mode, normalized = CryptoCore._prepare_text(text)
        alpha_mode, alphabet, index_map, modulus, mod_label = _alphabet_info(normalized)
        working = normalized if mode == "AR" else normalized.upper()

        g = math.gcd(m, modulus)
        inv_m = CryptoCore.mod_inverse(m, modulus)
        if g != 1 or inv_m is None:
            raise ValueError(f"Multiplier m={m} is not coprime with {modulus}")

        steps: list[AnalysisStep] = [
            AnalysisStep(
                index=1,
                phase="key",
                title=_t(lang, "التحقق من المفتاح والمعكوس الضربي", "Key Check & Modular Inverse"),
                explanation=_t(
                    lang,
                    f"الشرط الرياضي متحقق: القاسم المشترك الأكبر gcd({m}, {modulus}) = 1، ولذلك يوجد معكوس ضربي m⁻¹ = {inv_m} لأن {m} × {inv_m} ≡ 1 ({mod_label}).",
                    f"Invertibility satisfied: gcd({m}, {modulus}) = 1, yielding modular inverse m⁻¹ = {inv_m} because {m} * {inv_m} ≡ 1 ({mod_label}).",
                ),
                formula=(
                    f"E(x) = ({m}*x + {k}) {mod_label} | gcd({m},{modulus})=1, m^-1={inv_m}"
                    if op == "encrypt"
                    else f"D(y) = {inv_m}*(y - {k}) {mod_label} | {m}*{inv_m} ≡ 1 ({mod_label})"
                ),
                input_focus=f"m={m}, k={k}",
                output_focus=f"m⁻¹={inv_m}",
                intermediate="",
                visual_kind="affine_ring",
                visual_data={
                    "alphabet": alphabet,
                    "modulus": modulus,
                    "mod_label": mod_label,
                    "m": m,
                    "k": k,
                    "inv_m": inv_m,
                    "plain_idx": 0,
                    "res_idx": k % modulus if op == "encrypt" else (inv_m * (-k)) % modulus,
                    "operation": op,
                    "is_alpha": True,
                },
            )
        ]

        shown = working[: cls.MAX_CHAR_STEPS]
        truncated = len(working) > cls.MAX_CHAR_STEPS
        running = []
        for idx, ch in enumerate(shown, start=1):
            p_idx = index_map.get(ch)
            if p_idx is not None:
                if op == "encrypt":
                    c_idx = (m * p_idx + k) % modulus
                    formula = f"({m} * {p_idx} + {k}) {mod_label} = {m * p_idx + k} {mod_label} = {c_idx}"
                else:
                    c_idx = (inv_m * (p_idx - k)) % modulus
                    formula = f"{inv_m} * ({p_idx} - {k}) {mod_label} = {inv_m * (p_idx - k)} {mod_label} = {c_idx}"
                out_ch = alphabet[c_idx]
                running.append(out_ch)
                expl = _t(
                    lang,
                    f"تحويل «{ch}» (x={p_idx}) عبر الدالة الخطية {'التشفير' if op == 'encrypt' else 'العكسية'} يعطي الفهرس {c_idx} وهو الحرف «{out_ch}».",
                    f"Mapping '{ch}' (index {p_idx}) through the {'encryption' if op == 'encrypt' else 'inverse'} linear function gives index {c_idx} ('{out_ch}').",
                )
            else:
                c_idx = 0
                out_ch = ch
                running.append(out_ch)
                formula = f"'{ch}' -> '{ch}' (pass-through)"
                expl = _t(
                    lang,
                    f"الرمز «{ch if ch.strip() else 'مسافة'}» غير أبجدي ويبقى كما هو.",
                    f"Symbol '{ch if ch.strip() else 'space'}' is non-alphabetic and stays unchanged.",
                )
            steps.append(
                AnalysisStep(
                    index=len(steps) + 1,
                    phase="transform",
                    title=_t(lang, f"الحرف {idx}: {ch} → {out_ch}", f"Letter {idx}: {ch} -> {out_ch}"),
                    explanation=expl,
                    formula=formula,
                    input_focus=ch,
                    output_focus=out_ch,
                    intermediate="".join(running),
                    visual_kind="affine_ring",
                    visual_data={
                        "alphabet": alphabet,
                        "modulus": modulus,
                        "mod_label": mod_label,
                        "m": m,
                        "k": k,
                        "inv_m": inv_m,
                        "plain_idx": p_idx if p_idx is not None else 0,
                        "res_idx": c_idx,
                        "operation": op,
                        "is_alpha": p_idx is not None,
                        "char": ch,
                        "out_char": out_ch,
                    },
                )
            )

        steps.append(
            AnalysisStep(
                index=len(steps) + 1,
                phase="output",
                title=_t(lang, "النتيجة النهائية", "Final Output"),
                explanation=_t(
                    lang,
                    f"تم تطبيق التحويل المتآلف على جميع الأحرف ({len(working)}).",
                    f"Affine transformation completed for all {len(working)} character(s).",
                ),
                formula=f"m={m}, k={k}, m^-1={inv_m}, {mod_label}",
                input_focus=working,
                output_focus=final_output,
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": text, "prepared": working, "final": final_output},
            )
        )

        return AnalysisReport(
            cipher="Affine",
            operation=op,
            lang=lang,
            alphabet_mode=alpha_mode,
            original_text=text,
            prepared_text=working,
            final_output=final_output,
            key_summary=(
                ("m", str(m)),
                ("k", str(k)),
                ("m⁻¹", str(inv_m)),
                (f"gcd(m,{modulus})", str(g)),
            ),
            overview=_t(
                lang,
                f"دالة خطية {'E(x)=(m·x+k)' if op == 'encrypt' else 'D(y)=m⁻¹·(y-k)'} في حساب {mod_label}.",
                f"Linear modular mapping {'E(x)=(m·x+k)' if op == 'encrypt' else 'D(y)=m⁻¹·(y-k)'} {mod_label}.",
            ),
            steps=tuple(steps),
            truncated=truncated,
            total_items=len(working),
        )

    # ------------------------------------------------------------------
    # 3. Vigenère Cipher
    # ------------------------------------------------------------------
    @classmethod
    def _trace_vigenere(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        mode, normalized = CryptoCore._prepare_text(text)
        alpha_mode, alphabet, index_map, modulus, mod_label = _alphabet_info(normalized)
        working = normalized if mode == "AR" else normalized.upper()
        raw_key = str(keys[0])
        key = CryptoCore._require_arabic_key(raw_key, "Vigenère") if mode == "AR" else CryptoCore._require_latin_key(raw_key, "Vigenère")

        # Align keyword ONLY with alphabetic characters, matching CryptoCore
        aligned_stream: list[tuple[str, str | None, int | None]] = []
        key_idx = 0
        for ch in working[: cls.MAX_CHAR_STEPS]:
            if ch in index_map:
                kv = key[key_idx % len(key)]
                aligned_stream.append((ch, kv, index_map[kv]))
                key_idx += 1
            else:
                aligned_stream.append((ch, None, None))

        key_preview = "".join(kv if kv is not None else "·" for _, kv, _ in aligned_stream)
        steps: list[AnalysisStep] = [
            AnalysisStep(
                index=1,
                phase="key",
                title=_t(lang, "محاذاة الكلمة المفتاحية مع النص", "Key Stream Alignment"),
                explanation=_t(
                    lang,
                    f"تُكرَّر الكلمة المفتاحية «{key}» دوريًا فوق الحروف الأبجدية فقط، وتُترك المسافات والرموز دون استهلاك لحرف من المفتاح.",
                    f"Keyword '{key}' repeats cyclically over alphabetic letters only; spaces and symbols do not advance the key index.",
                ),
                formula=f"key='{key}' (len={len(key)}) | stream='{key_preview}'",
                input_focus=working[: cls.MAX_CHAR_STEPS],
                output_focus=key_preview,
                intermediate="",
                visual_kind="vigenere_strip",
                visual_data={
                    "alphabet": alphabet,
                    "modulus": modulus,
                    "mod_label": mod_label,
                    "key_char": key[0],
                    "key_shift": index_map[key[0]],
                    "plain_idx": index_map.get(working[0], 0),
                    "res_idx": (
                        (index_map.get(working[0], 0) + index_map[key[0]]) % modulus
                        if op == "encrypt"
                        else (index_map.get(working[0], 0) - index_map[key[0]]) % modulus
                    ),
                    "operation": op,
                    "aligned_stream": aligned_stream,
                    "active_pos": -1,
                    "is_alpha": True,
                },
            )
        ]

        truncated = len(working) > cls.MAX_CHAR_STEPS
        running = []
        for idx, (ch, kv, k_shift) in enumerate(aligned_stream):
            p_idx = index_map.get(ch)
            if p_idx is not None and kv is not None and k_shift is not None:
                if op == "encrypt":
                    c_idx = (p_idx + k_shift) % modulus
                    formula = f"P={p_idx} ({ch}) + K={k_shift} ({kv}) -> ({p_idx} + {k_shift}) {mod_label} = {c_idx} ({alphabet[c_idx]})"
                else:
                    c_idx = (p_idx - k_shift) % modulus
                    formula = f"C={p_idx} ({ch}) - K={k_shift} ({kv}) -> ({p_idx} - {k_shift}) {mod_label} = {c_idx} ({alphabet[c_idx]})"
                out_ch = alphabet[c_idx]
                running.append(out_ch)
                expl = _t(
                    lang,
                    f"يقابل الحرف «{ch}» ({p_idx}) حرفُ المفتاح «{kv}» (إزاحة {k_shift}). "
                    + (f"نجمع الإزاحة +{k_shift}" if op == "encrypt" else f"نطرح الإزاحة -{k_shift}")
                    + f" لنحصل على «{out_ch}» ({c_idx}).",
                    f"Letter '{ch}' ({p_idx}) aligns with key '{kv}' (shift {k_shift}). "
                    + (f"Adding +{k_shift}" if op == "encrypt" else f"Subtracting -{k_shift}")
                    + f" yields '{out_ch}' ({c_idx}).",
                )
            else:
                c_idx = 0
                out_ch = ch
                running.append(out_ch)
                formula = f"'{ch}' -> '{ch}' (key index unchanged)"
                expl = _t(
                    lang,
                    f"الرمز «{ch if ch.strip() else 'مسافة'}» غير أبجدي، فيبقى كما هو ولا يتقدم مؤشر المفتاح.",
                    f"Symbol '{ch if ch.strip() else 'space'}' is non-alphabetic; kept unchanged without advancing key index.",
                )
            steps.append(
                AnalysisStep(
                    index=len(steps) + 1,
                    phase="transform",
                    title=_t(lang, f"الحرف {idx + 1}: {ch} → {out_ch}", f"Letter {idx + 1}: {ch} -> {out_ch}"),
                    explanation=expl,
                    formula=formula,
                    input_focus=f"{ch} [{kv or '-'}]",
                    output_focus=out_ch,
                    intermediate="".join(running),
                    visual_kind="vigenere_strip",
                    visual_data={
                        "alphabet": alphabet,
                        "modulus": modulus,
                        "mod_label": mod_label,
                        "key_char": kv if kv is not None else key[0],
                        "key_shift": k_shift if k_shift is not None else 0,
                        "plain_idx": p_idx if p_idx is not None else 0,
                        "res_idx": c_idx,
                        "operation": op,
                        "aligned_stream": aligned_stream,
                        "active_pos": idx,
                        "is_alpha": p_idx is not None,
                        "char": ch,
                        "out_char": out_ch,
                    },
                )
            )

        steps.append(
            AnalysisStep(
                index=len(steps) + 1,
                phase="output",
                title=_t(lang, "النتيجة النهائية", "Final Output"),
                explanation=_t(
                    lang,
                    f"تمت معالجة النص بالكامل ({len(working)} حرف/رمز) باستخدام الكلمة المفتاحية «{key}».",
                    f"Processed all {len(working)} character(s) using keyword '{key}'.",
                ),
                formula=f"key='{key}', {mod_label}",
                input_focus=working,
                output_focus=final_output,
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": text, "prepared": working, "final": final_output},
            )
        )

        return AnalysisReport(
            cipher="Vigenere",
            operation=op,
            lang=lang,
            alphabet_mode=alpha_mode,
            original_text=text,
            prepared_text=working,
            final_output=final_output,
            key_summary=(
                (_t(lang, "المفتاح", "Keyword"), key),
                (_t(lang, "طول المفتاح", "Key Length"), str(len(key))),
                (_t(lang, "الأبجدية", "Modulus"), f"{modulus} ({alpha_mode})"),
            ),
            overview=_t(
                lang,
                "تشفير متعدد الأبجديات يطبّق إزاحة قيصر متغيرة لكل حرف حسب الحرف المقابل في الكلمة المفتاحية.",
                "Polyalphabetic cipher applying variable Caesar shifts driven by a repeating keyword.",
            ),
            steps=tuple(steps),
            truncated=truncated,
            total_items=len(working),
        )

    # ------------------------------------------------------------------
    # 4. Playfair Cipher
    # ------------------------------------------------------------------
    @classmethod
    def _trace_playfair(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        key = str(keys[0])
        mode, normalized = CryptoCore._prepare_text(text)
        if any(not (char.isalpha() or char.isspace()) for char in normalized):
            raise ValueError("Playfair text must contain letters and spaces only")
        alpha_mode = "AR" if mode == "AR" else "EN"
        matrix = CryptoCore.playfair_matrix(key, mode)
        rows, cols = len(matrix), len(matrix[0])
        filler = "ط" if mode == "AR" else "X"

        norm_key = normalize_arabic(key.strip()) if mode == "AR" else key.strip().upper().replace("J", "I")
        key_cells: list[tuple[int, int]] = []
        seen_k = set()
        for ch in norm_key:
            if ch not in seen_k:
                seen_k.add(ch)
                pos = CryptoCore._find_pos(matrix, ch)
                if pos is not None:
                    key_cells.append(pos)

        steps: list[AnalysisStep] = [
            AnalysisStep(
                index=1,
                phase="key",
                title=_t(lang, f"بناء مصفوفة بلايفير ({rows}×{cols})", f"Build {rows}×{cols} Playfair Matrix"),
                explanation=_t(
                    lang,
                    f"نُدرج حروف المفتاح الفريدة أولًا في شبكة {rows}×{cols} ثم نكمل ببقية حروف الأبجدية"
                    + ("" if mode == "AR" else " (مع دمج J داخل I)."),
                    f"Unique keyword letters fill the top of the {rows}×{cols} grid, followed by remaining alphabet letters"
                    + ("" if mode == "AR" else " (merging J into I)."),
                ),
                formula=f"grid={rows}x{cols} ({rows * cols} cells), key='{norm_key}'",
                input_focus=key,
                output_focus=f"{rows}×{cols}",
                intermediate="",
                visual_kind="playfair_grid",
                visual_data={
                    "matrix": matrix,
                    "key_cells": key_cells,
                    "in_cells": [],
                    "out_cells": [],
                    "rule": "key",
                    "operation": op,
                },
            )
        ]

        if mode == "AR":
            grid_text = "".join(ch for ch in normalized if ch in ARABIC_INDEX)
        else:
            grid_text = "".join(
                ch for ch in normalized.upper().replace("J", "I" if op == "encrypt" else "J").replace(" ", "") if "A" <= ch <= "Z"
            )

        if op == "encrypt":
            prepared = CryptoCore._playfair_prepared(grid_text, filler)
            prep_expl = _t(
                lang,
                f"إزالة المسافات، وفصل أي حرفين متكررين داخل نفس الزوج بحرف الحشو «{filler}»، وإضافة «{filler}» إذا كان الطول فرديًا.",
                f"Removed spaces, inserted filler '{filler}' between duplicate letters in a pair, and padded odd length with '{filler}'.",
            )
        else:
            if len(grid_text) % 2:
                raise ValueError("Ciphertext length must be even")
            prepared = grid_text
            prep_expl = _t(
                lang,
                "في فك التشفير لا نضيف أحرف حشو؛ نقسم النص المشفّر مباشرة إلى أزواج متتالية من حرفين.",
                "During decryption no filler is inserted; ciphertext is split directly into consecutive 2-letter pairs.",
            )

        pairs = [prepared[i : i + 2] for i in range(0, len(prepared), 2)]
        pairs_spaced = " ".join(pairs)
        steps.append(
            AnalysisStep(
                index=2,
                phase="prep",
                title=_t(lang, "تقسيم النص إلى أزواج", "Digraph Pair Preparation"),
                explanation=prep_expl,
                formula=f"pairs ({len(pairs)}): {pairs_spaced}",
                input_focus=grid_text,
                output_focus=pairs_spaced,
                intermediate="",
                visual_kind="playfair_grid",
                visual_data={
                    "matrix": matrix,
                    "key_cells": key_cells,
                    "in_cells": [],
                    "out_cells": [],
                    "rule": "prep",
                    "operation": op,
                    "pairs": pairs,
                },
            )
        )

        shown_pairs = pairs[: cls.MAX_PAIR_STEPS]
        truncated = len(pairs) > cls.MAX_PAIR_STEPS
        delta = 1 if op == "encrypt" else -1
        raw_out_parts: list[str] = []

        for idx, pair in enumerate(shown_pairs, start=1):
            a, b = pair[0], pair[1]
            r1, c1 = CryptoCore._find_pos(matrix, a)
            r2, c2 = CryptoCore._find_pos(matrix, b)
            if r1 == r2:
                nr1, nc1 = r1, (c1 + delta) % cols
                nr2, nc2 = r2, (c2 + delta) % cols
                rule = "row"
                rule_ar = "نفس الصف: إزاحة لليمين" if op == "encrypt" else "نفس الصف: إزاحة لليسار"
                rule_en = "Same row: shift right" if op == "encrypt" else "Same row: shift left"
            elif c1 == c2:
                nr1, nc1 = (r1 + delta) % rows, c1
                nr2, nc2 = (r2 + delta) % rows, c2
                rule = "col"
                rule_ar = "نفس العمود: إزاحة لأسفل" if op == "encrypt" else "نفس العمود: إزاحة لأعلى"
                rule_en = "Same column: shift down" if op == "encrypt" else "Same column: shift up"
            else:
                nr1, nc1 = r1, c2
                nr2, nc2 = r2, c1
                rule = "rect"
                rule_ar = "مستطيل: تبادل الأعمدة"
                rule_en = "Rectangle: swap columns"

            out_a, out_b = matrix[nr1][nc1], matrix[nr2][nc2]
            raw_out_parts.append(out_a + out_b)
            steps.append(
                AnalysisStep(
                    index=len(steps) + 1,
                    phase="transform",
                    title=_t(lang, f"الزوج {idx}: {a}{b} → {out_a}{out_b}", f"Pair {idx}: {a}{b} -> {out_a}{out_b}"),
                    explanation=_t(
                        lang,
                        f"{rule_ar}. موقع «{a}» ({r1},{c1}) ينتقل إلى «{out_a}» ({nr1},{nc1})، و«{b}» ({r2},{c2}) إلى «{out_b}» ({nr2},{nc2}).",
                        f"{rule_en}. '{a}' at ({r1},{c1}) maps to '{out_a}' ({nr1},{nc1}), and '{b}' at ({r2},{c2}) maps to '{out_b}' ({nr2},{nc2}).",
                    ),
                    formula=f"({a}[{r1},{c1}], {b}[{r2},{c2}]) --[{rule}]--> ({out_a}[{nr1},{nc1}], {out_b}[{nr2},{nc2}])",
                    input_focus=a + b,
                    output_focus=out_a + out_b,
                    intermediate="".join(raw_out_parts),
                    visual_kind="playfair_grid",
                    visual_data={
                        "matrix": matrix,
                        "key_cells": key_cells,
                        "in_cells": [(r1, c1), (r2, c2)],
                        "out_cells": [(nr1, nc1), (nr2, nc2)],
                        "in_pair": (a, b),
                        "out_pair": (out_a, out_b),
                        "rule": rule,
                        "operation": op,
                    },
                )
            )

        out_expl = (
            _t(
                lang,
                f"تم جمع جميع الأزواج المشفّرة ({len(pairs)} زوجًا) لتكوين النص المشفّر النهائي.",
                f"Combined all {len(pairs)} encrypted digraph(s) into the final ciphertext.",
            )
            if op == "encrypt"
            else _t(
                lang,
                f"تم فك تشفير جميع الأزواج ({len(pairs)} زوجًا) مع إزالة حشو «{filler}» المضاف بين الحروف المتكررة.",
                f"Decrypted all {len(pairs)} digraph(s) and stripped '{filler}' filler between repeated letters.",
            )
        )
        steps.append(
            AnalysisStep(
                index=len(steps) + 1,
                phase="output",
                title=_t(lang, "النتيجة النهائية", "Final Output"),
                explanation=out_expl,
                formula=f"pairs={len(pairs)} -> '{final_output}'",
                input_focus=pairs_spaced,
                output_focus=final_output,
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": text, "prepared": pairs_spaced, "final": final_output},
            )
        )

        return AnalysisReport(
            cipher="Playfair",
            operation=op,
            lang=lang,
            alphabet_mode=alpha_mode,
            original_text=text,
            prepared_text=pairs_spaced,
            final_output=final_output,
            key_summary=(
                (_t(lang, "المفتاح", "Key"), norm_key),
                (_t(lang, "أبعاد الشبكة", "Grid"), f"{rows}×{cols}"),
                (_t(lang, "عدد الأزواج", "Pairs"), str(len(pairs))),
            ),
            overview=_t(
                lang,
                f"تشفير أزواج الحروف اعتمادًا على مواقعها الهندسية داخل شبكة {rows}×{cols}.",
                f"Digraph substitution cipher governed by geometric row, column, and rectangle rules on a {rows}×{cols} grid.",
            ),
            steps=tuple(steps),
            truncated=truncated,
            total_items=len(pairs),
        )

    # ------------------------------------------------------------------
    # 5. Hill Cipher
    # ------------------------------------------------------------------
    @classmethod
    def _trace_hill(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        mode, normalized = CryptoCore._prepare_text(text)
        alpha_mode, alphabet, index_map, modulus, mod_label = _alphabet_info(normalized)
        if any(not (char.isalpha() or char.isspace()) for char in normalized):
            raise ValueError("Hill text must contain letters and spaces only")

        matrix = CryptoCore.hill_matrix(str(keys[0]), mode)
        det = (matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]) % modulus
        inv_det = CryptoCore.mod_inverse(det, modulus)

        if op == "decrypt":
            if inv_det is None:
                raise ValueError(f"Matrix is not invertible (det={det}, {mod_label})")
            use_matrix = [
                [(matrix[1][1] * inv_det) % modulus, (-matrix[0][1] * inv_det) % modulus],
                [(-matrix[1][0] * inv_det) % modulus, (matrix[0][0] * inv_det) % modulus],
            ]
            matrix_expl = _t(
                lang,
                f"محدد المصفوفة det(K) = {det} ومعكوسه {inv_det} ({mod_label}). نضرب المصفوفة المرافقة بـ {inv_det} لنحصل على K⁻¹.",
                f"Determinant det(K) = {det} and its modular inverse is {inv_det} ({mod_label}). Scaling the adjugate gives K⁻¹.",
            )
            key_formula = (
                f"det={det}, det^-1={inv_det} | K^-1=[[{use_matrix[0][0]},{use_matrix[0][1]}],[{use_matrix[1][0]},{use_matrix[1][1]}]] {mod_label}"
            )
        else:
            use_matrix = matrix
            inv_note = (
                _t(lang, f"المحدد det={det} قابل للعكس (det⁻¹={inv_det}).", f"Determinant det={det} is invertible (det⁻¹={inv_det}).")
                if inv_det is not None
                else _t(lang, f"تنبيه: det={det} غير قابل للعكس {mod_label} (لن يُفك التشفير!).", f"Note: det={det} is not invertible {mod_label} (decryption impossible).")
            )
            matrix_expl = _t(
                lang,
                f"بناء مصفوفة التشفير K 2×2 من المفتاح. {inv_note}",
                f"Constructed 2×2 encryption matrix K. {inv_note}",
            )
            key_formula = f"K=[[{matrix[0][0]},{matrix[0][1]}],[{matrix[1][0]},{matrix[1][1]}]], det(K)={det} {mod_label}"

        steps: list[AnalysisStep] = [
            AnalysisStep(
                index=1,
                phase="key",
                title=_t(lang, "مصفوفة المفتاح والمحدد", "Key Matrix & Determinant"),
                explanation=matrix_expl,
                formula=key_formula,
                input_focus=str(keys[0]),
                output_focus=f"det={det}",
                intermediate="",
                visual_kind="hill_matrix",
                visual_data={
                    "matrix": use_matrix,
                    "original_matrix": matrix,
                    "det": det,
                    "inv_det": inv_det,
                    "modulus": modulus,
                    "mod_label": mod_label,
                    "operation": op,
                    "in_vec": None,
                    "out_vec": None,
                    "in_chars": "",
                    "out_chars": "",
                },
            )
        ]

        if mode == "EN":
            grid_text = "".join(c for c in normalized.upper().replace(" ", "") if "A" <= c <= "Z")
            pad_ch = "X"
        else:
            grid_text = "".join(ch for ch in normalized if ch in ARABIC_INDEX)
            pad_ch = "ط"

        if op == "encrypt" and len(grid_text) % 2 != 0:
            grid_text += pad_ch
        elif op == "decrypt" and len(grid_text) % 2 != 0:
            raise ValueError("Hill ciphertext must have an even number of letters")

        pairs = [grid_text[i : i + 2] for i in range(0, len(grid_text), 2)]
        shown_pairs = pairs[: cls.MAX_PAIR_STEPS]
        truncated = len(pairs) > cls.MAX_PAIR_STEPS
        running: list[str] = []

        for idx, pair in enumerate(shown_pairs, start=1):
            v1, v2 = index_map[pair[0]], index_map[pair[1]]
            r1 = (use_matrix[0][0] * v1 + use_matrix[0][1] * v2) % modulus
            r2 = (use_matrix[1][0] * v1 + use_matrix[1][1] * v2) % modulus
            out_pair = alphabet[r1] + alphabet[r2]
            running.append(out_pair)
            m_name = "K" if op == "encrypt" else "K^-1"
            in_lbl = "P" if op == "encrypt" else "C"
            out_lbl = "C" if op == "encrypt" else "P"
            formula = (
                f"{m_name}*{in_lbl}=[{use_matrix[0][0]}*{v1}+{use_matrix[0][1]}*{v2}, "
                f"{use_matrix[1][0]}*{v1}+{use_matrix[1][1]}*{v2}] {mod_label} = [{r1}, {r2}] -> {out_pair}"
            )
            steps.append(
                AnalysisStep(
                    index=len(steps) + 1,
                    phase="transform",
                    title=_t(lang, f"المتجه {idx}: {pair} → {out_pair}", f"Vector {idx}: {pair} -> {out_pair}"),
                    explanation=_t(
                        lang,
                        f"ضرب المصفوفة في المتجه [{v1}, {v2}] ({pair}) ينتج [{r1}, {r2}] ({out_pair}) ضمن {mod_label}.",
                        f"Multiplying matrix by vector [{v1}, {v2}] ('{pair}') yields [{r1}, {r2}] ('{out_pair}') {mod_label}.",
                    ),
                    formula=formula,
                    input_focus=f"{in_lbl}={pair}",
                    output_focus=f"{out_lbl}={out_pair}",
                    intermediate="".join(running),
                    visual_kind="hill_matrix",
                    visual_data={
                        "matrix": use_matrix,
                        "det": det,
                        "inv_det": inv_det,
                        "modulus": modulus,
                        "mod_label": mod_label,
                        "operation": op,
                        "in_vec": (v1, v2),
                        "out_vec": (r1, r2),
                        "in_chars": pair,
                        "out_chars": out_pair,
                    },
                )
            )

        steps.append(
            AnalysisStep(
                index=len(steps) + 1,
                phase="output",
                title=_t(lang, "النتيجة النهائية", "Final Output"),
                explanation=_t(
                    lang,
                    f"اكتمل ضرب المصفوفات لجميع الأزواج ({len(pairs)} زوجًا).",
                    f"Completed matrix multiplication for all {len(pairs)} vector pair(s).",
                ),
                formula=f"pairs={len(pairs)}, {mod_label}",
                input_focus=" ".join(pairs),
                output_focus=final_output,
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": text, "prepared": " ".join(pairs), "final": final_output},
            )
        )

        return AnalysisReport(
            cipher="Hill",
            operation=op,
            lang=lang,
            alphabet_mode=alpha_mode,
            original_text=text,
            prepared_text=" ".join(pairs),
            final_output=final_output,
            key_summary=(
                (_t(lang, "المصفوفة K", "Matrix K"), f"[{matrix[0][0]} {matrix[0][1]}; {matrix[1][0]} {matrix[1][1]}]"),
                ("det(K)", str(det)),
                ("det⁻¹", str(inv_det) if inv_det is not None else "—"),
                (_t(lang, "الحساب", "Modulus"), mod_label),
            ),
            overview=_t(
                lang,
                f"تشفير جبري خطي بضرب كل زوج حروف كمُتَّجه 2×1 في مصفوفة {'K' if op == 'encrypt' else 'K⁻¹'} {mod_label}.",
                f"Linear algebraic cipher multiplying 2×1 letter vectors by matrix {'K' if op == 'encrypt' else 'K⁻¹'} {mod_label}.",
            ),
            steps=tuple(steps),
            truncated=truncated,
            total_items=len(pairs),
        )

    # ------------------------------------------------------------------
    # 6. Diffie-Hellman Key Exchange + Shift
    # ------------------------------------------------------------------
    @classmethod
    def _trace_dh(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        p, g, a, b = (int(keys[0]), int(keys[1]), int(keys[2]), int(keys[3]))
        secret = int(CryptoCore.diffie_hellman_exchange(p, g, a, b, lang))
        A = pow(g, a, p)
        B = pow(g, b, p)
        s_kaido = pow(B, a, p)
        s_alex = pow(A, b, p)

        mode, normalized = CryptoCore._prepare_text(text)
        alpha_mode, alphabet, index_map, modulus, mod_label = _alphabet_info(normalized)
        working = normalized if mode == "AR" else normalized.upper()
        shift_val = (secret % modulus) or 1
        signed_shift = shift_val if op == "encrypt" else -shift_val

        flow_data = {
            "p": p,
            "g": g,
            "a": a,
            "b": b,
            "A": A,
            "B": B,
            "s_kaido": s_kaido,
            "s_alex": s_alex,
            "shift": shift_val,
            "signed_shift": signed_shift,
            "operation": op,
            "modulus": modulus,
            "mod_label": mod_label,
        }

        steps = (
            AnalysisStep(
                index=1,
                phase="key",
                title=_t(lang, "أولًا: القيم العامة والأسرار الخاصة", "1. Public Parameters & Private Keys"),
                explanation=_t(
                    lang,
                    f"يتفق الطرفان علنًا على العدد الأولي p={p} والمولّد g={g}. يختار KAIDO سرًا خاصًا a={a}، ويختار ALEX سرًا خاصًا b={b} دون إرسالهما أبدًا.",
                    f"Both parties agree publicly on prime p={p} and generator g={g}. KAIDO keeps a={a} secret; ALEX keeps b={b} secret.",
                ),
                formula=f"Public: p={p}, g={g} | Private: a={a}, b={b}",
                input_focus=f"p={p}, g={g}",
                output_focus=f"a={a}, b={b}",
                intermediate="",
                visual_kind="dh_flow",
                visual_data={**flow_data, "stage": "params"},
            ),
            AnalysisStep(
                index=2,
                phase="exchange",
                title=_t(lang, "ثانيًا: حساب وتبادل المفاتيح العامة", "2. Compute & Exchange Public Keys"),
                explanation=_t(
                    lang,
                    f"يحسب KAIDO القيمة العامة A = {g}^{a} mod {p} = {A} ويرسلها علنًا، ويحسب ALEX القيمة B = {g}^{b} mod {p} = {B} ويرسلها عبر القناة العامة.",
                    f"KAIDO computes public A = {g}^{a} mod {p} = {A} and sends it; ALEX computes B = {g}^{b} mod {p} = {B} and sends it over the open channel.",
                ),
                formula=f"A = {g}^{a} mod {p} = {A}  |  B = {g}^{b} mod {p} = {B}",
                input_focus=f"A={A}",
                output_focus=f"B={B}",
                intermediate="",
                visual_kind="dh_flow",
                visual_data={**flow_data, "stage": "exchange"},
            ),
            AnalysisStep(
                index=3,
                phase="key",
                title=_t(lang, "ثالثًا: اشتقاق المفتاح السري المشترك", "3. Derive Identical Shared Secret"),
                explanation=_t(
                    lang,
                    f"يحسب كل طرف نفس المفتاح السري محليًا: KAIDO يحسب B^a mod p = {B}^{a} mod {p} = {s_kaido}، وALEX يحسب A^b mod p = {A}^{b} mod {p} = {s_alex}.",
                    f"Each derives the exact same secret locally: KAIDO computes B^a mod p = {B}^{a} mod {p} = {s_kaido}; ALEX computes A^b mod p = {A}^{b} mod {p} = {s_alex}.",
                ),
                formula=f"s_KAIDO = {B}^{a} mod {p} = {s_kaido}  ==  s_ALEX = {A}^{b} mod {p} = {s_alex}",
                input_focus=f"A={A}, B={B}",
                output_focus=f"s={secret}",
                intermediate=str(secret),
                visual_kind="dh_flow",
                visual_data={**flow_data, "stage": "secret"},
            ),
            AnalysisStep(
                index=4,
                phase="transform",
                title=_t(
                    lang,
                    f"4. تطبيق السر في {'التشفير' if op == 'encrypt' else 'فك التشفير'}",
                    f"4. Apply Shared Secret to {'Encrypt' if op == 'encrypt' else 'Decrypt'}",
                ),
                explanation=_t(
                    lang,
                    f"نشتق إزاحة غير صفرية من المفتاح المشترك: shift = ({secret} {mod_label}) or 1 = {shift_val}، ثم نزيح حروف النص بمقدار {signed_shift:+d}.",
                    f"Derive non-zero shift from shared secret: shift = ({secret} {mod_label}) or 1 = {shift_val}, then shift letters by {signed_shift:+d}.",
                ),
                formula=f"shift = ({secret} {mod_label}) or 1 = {shift_val} -> applied {signed_shift:+d}",
                input_focus=working[:20],
                output_focus=final_output[:20],
                intermediate=final_output,
                visual_kind="dh_flow",
                visual_data={**flow_data, "stage": "apply", "sample_in": working[:10], "sample_out": final_output[:10]},
            ),
            AnalysisStep(
                index=5,
                phase="output",
                title=_t(lang, "النتيجة النهائية", "Final Output"),
                explanation=_t(
                    lang,
                    f"المفتاح المشترك المتطابق s = {secret} أتمّ العملية بنجاح.",
                    f"Shared secret s = {secret} completed the operation.",
                ),
                formula=f"secret={secret}, shift={signed_shift:+d}",
                input_focus=working,
                output_focus=final_output,
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": text, "prepared": working, "final": final_output},
            ),
        )

        return AnalysisReport(
            cipher="DiffieHellman",
            operation=op,
            lang=lang,
            alphabet_mode=alpha_mode,
            original_text=text,
            prepared_text=working,
            final_output=final_output,
            key_summary=(
                ("p, g", f"{p}, {g}"),
                ("A, B", f"{A}, {B}"),
                (_t(lang, "السر المشترك", "Secret s"), str(secret)),
                (_t(lang, "الإزاحة", "Shift"), f"{signed_shift:+d}"),
            ),
            overview=_t(
                lang,
                "بروتوكول ديفي-هيلمان لتبادل المفتاح السري عبر قناة عامة دون إرساله، ثم استخدامه في تشفير/فك تشفير النص.",
                "Diffie-Hellman key exchange derives a shared secret over a public channel, then uses it to shift the text.",
            ),
            steps=steps,
            truncated=False,
            total_items=len(steps),
        )

    # ------------------------------------------------------------------
    # 7. RSA
    # ------------------------------------------------------------------
    @classmethod
    def _trace_rsa(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        p, q, e = int(keys[0]), int(keys[1]), int(keys[2])
        n = p * q
        phi = (p - 1) * (q - 1)
        d = CryptoCore.mod_inverse(e, phi)
        if d is None:
            raise ValueError("No modular inverse for e modulo phi")

        steps: list[AnalysisStep] = [
            AnalysisStep(
                index=1,
                phase="key",
                title=_t(lang, "أولًا: حساب المعامل n ودالة أويلر φ(n)", "1. Compute Modulus n & Totient φ(n)"),
                explanation=_t(
                    lang,
                    f"نضرب العددين الأوليين p={p} و q={q} لنحصل على المعامل المشترك n = {n}، ثم نحسب دالة أويلر φ(n) = ({p}-1)×({q}-1) = {phi}.",
                    f"Multiply primes p={p} and q={q} to get modulus n = {n}, then compute Euler's totient φ(n) = ({p}-1)*({q}-1) = {phi}.",
                ),
                formula=f"n = {p} * {q} = {n}  |  phi(n) = ({p}-1)*({q}-1) = {phi}",
                input_focus=f"p={p}, q={q}",
                output_focus=f"n={n}, φ={phi}",
                intermediate="",
                visual_kind="rsa_power",
                visual_data={"stage": "keygen", "p": p, "q": q, "n": n, "phi": phi, "e": e, "d": d, "operation": op},
            ),
            AnalysisStep(
                index=2,
                phase="key",
                title=_t(lang, "ثانيًا: المفتاح العام (e, n) والمفتاح الخاص (d, n)", "2. Public Key (e, n) & Private Key (d, n)"),
                explanation=_t(
                    lang,
                    f"الأس العام e={e} أوليّ نسبيًا مع φ(n)={phi}. نحسب الأس الخاص d={d} عبر خوارزمية إقليدس الموسعة بحيث e×d ≡ 1 (mod φ(n)).",
                    f"Public exponent e={e} is coprime to φ(n)={phi}. Extended Euclid yields private exponent d={d} satisfying e*d ≡ 1 (mod φ(n)).",
                ),
                formula=f"Public=({e}, {n})  |  Private=({d}, {n})  |  {e}*{d} mod {phi} = {(e * d) % phi}",
                input_focus=f"e={e}",
                output_focus=f"d={d}",
                intermediate="",
                visual_kind="rsa_power",
                visual_data={"stage": "keys", "p": p, "q": q, "n": n, "phi": phi, "e": e, "d": d, "operation": op},
            ),
        ]

        if op == "encrypt":
            items = list(text)
            shown = items[: cls.MAX_RSA_STEPS]
            truncated = len(items) > cls.MAX_RSA_STEPS
            running: list[str] = []
            for idx, ch in enumerate(shown, start=1):
                m_val = ord(ch)
                c_val = pow(m_val, e, n)
                running.append(str(c_val))
                disp_ch = ch if ch.isprintable() and ch.strip() else repr(ch)
                steps.append(
                    AnalysisStep(
                        index=len(steps) + 1,
                        phase="transform",
                        title=_t(lang, f"تشفير الحرف {idx}: {disp_ch} → {c_val}", f"Encrypt Char {idx}: {disp_ch} -> {c_val}"),
                        explanation=_t(
                            lang,
                            f"تحويل «{disp_ch}» إلى رمزه العددي m={m_val}، ثم الرفع للأس العام e={e} باقي القسمة على n={n} لينتج c={c_val}.",
                            f"Convert '{disp_ch}' to code point m={m_val}, then compute modular power m^e mod n = {m_val}^{e} mod {n} = {c_val}.",
                        ),
                        formula=f"m = ord({disp_ch}) = {m_val}  |  c = {m_val}^{e} mod {n} = {c_val}",
                        input_focus=f"{disp_ch} ({m_val})",
                        output_focus=str(c_val),
                        intermediate=",".join(running),
                        visual_kind="rsa_power",
                        visual_data={
                            "stage": "power",
                            "operation": op,
                            "in_label": disp_ch,
                            "m": m_val,
                            "c": c_val,
                            "exp": e,
                            "exp_name": "e",
                            "n": n,
                            "p": p,
                            "q": q,
                            "phi": phi,
                            "e": e,
                            "d": d,
                        },
                    )
                )
        else:
            nums = [int(x) for x in re.findall(r"\d+", text)]
            shown_nums = nums[: cls.MAX_RSA_STEPS]
            truncated = len(nums) > cls.MAX_RSA_STEPS
            items = nums
            running_chars: list[str] = []
            for idx, c_val in enumerate(shown_nums, start=1):
                m_val = pow(c_val, d, n)
                ch = chr(m_val)
                disp_ch = ch if ch.isprintable() and ch.strip() else repr(ch)
                running_chars.append(ch)
                steps.append(
                    AnalysisStep(
                        index=len(steps) + 1,
                        phase="transform",
                        title=_t(lang, f"فك الرقم {idx}: {c_val} → {disp_ch}", f"Decrypt Block {idx}: {c_val} -> {disp_ch}"),
                        explanation=_t(
                            lang,
                            f"رفع الرقم المشفر c={c_val} إلى الأس الخاص d={d} باقي القسمة على n={n} يعيد m={m_val} المقابل للحرف «{disp_ch}».",
                            f"Raise ciphertext c={c_val} to private exponent d={d} mod n={n} to recover m={m_val} ('{disp_ch}').",
                        ),
                        formula=f"m = {c_val}^{d} mod {n} = {m_val}  ->  chr({m_val}) = {disp_ch}",
                        input_focus=str(c_val),
                        output_focus=f"{disp_ch} ({m_val})",
                        intermediate="".join(running_chars),
                        visual_kind="rsa_power",
                        visual_data={
                            "stage": "power",
                            "operation": op,
                            "in_label": str(c_val),
                            "m": m_val,
                            "c": c_val,
                            "exp": d,
                            "exp_name": "d",
                            "n": n,
                            "p": p,
                            "q": q,
                            "phi": phi,
                            "e": e,
                            "d": d,
                            "out_char": disp_ch,
                        },
                    )
                )

        steps.append(
            AnalysisStep(
                index=len(steps) + 1,
                phase="output",
                title=_t(lang, "النتيجة النهائية", "Final Output"),
                explanation=_t(
                    lang,
                    f"اكتمل {'التشفير بالمفتاح العام' if op == 'encrypt' else 'فك التشفير بالمفتاح الخاص'} لجميع العناصر ({len(items)}).",
                    f"Completed {'public-key encryption' if op == 'encrypt' else 'private-key decryption'} for all {len(items)} element(s).",
                ),
                formula=f"n={n}, phi={phi}, e={e}, d={d}",
                input_focus=text,
                output_focus=final_output,
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": text, "prepared": text, "final": final_output},
            )
        )

        return AnalysisReport(
            cipher="RSA",
            operation=op,
            lang=lang,
            alphabet_mode="NUM",
            original_text=text,
            prepared_text=text,
            final_output=final_output,
            key_summary=(
                ("p, q", f"{p}, {q}"),
                ("n", str(n)),
                ("φ(n)", str(phi)),
                ("e (pub)", str(e)),
                ("d (priv)", str(d)),
            ),
            overview=_t(
                lang,
                "تشفير غير متماثل يستخدم المفتاح العام (e, n) للتشفير والمفتاح الخاص (d, n) لفك التشفير.",
                "Asymmetric cryptosystem using public key (e, n) to encrypt and private key (d, n) to decrypt.",
            ),
            steps=tuple(steps),
            truncated=truncated,
            total_items=len(items),
        )

    # ------------------------------------------------------------------
    # 8. Simplified DES (S-DES)
    # ------------------------------------------------------------------
    @classmethod
    def _trace_sdes(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        key = str(keys[0]).replace(" ", "")
        pt = text.replace(" ", "")
        if len(pt) != 8 or not all(c in "01" for c in pt):
            raise ValueError("S-DES input must be 8 binary bits")
        K1, K2 = CryptoCore.sdes_keygen(key)

        p10 = CryptoCore._sdes_permute(key, CryptoCore.SDES_P10)

        subkeys = ((K1, "K1"), (K2, "K2")) if op == "encrypt" else ((K2, "K2"), (K1, "K1"))

        ip_block = CryptoCore._sdes_permute(pt, CryptoCore.SDES_IP)
        L0, R0 = ip_block[:4], ip_block[4:]

        # Round 1
        sk1, sk1_lbl = subkeys[0]
        ep1 = CryptoCore._sdes_permute(R0, CryptoCore.SDES_EP)
        xor1 = CryptoCore._sdes_xor(ep1, sk1)
        s0_1 = CryptoCore._sdes_sbox(xor1[:4], CryptoCore.SDES_S0)
        s1_1 = CryptoCore._sdes_sbox(xor1[4:], CryptoCore.SDES_S1)
        f1 = CryptoCore._sdes_permute(s0_1 + s1_1, CryptoCore.SDES_P4)
        L1, R1 = R0, CryptoCore._sdes_xor(L0, f1)

        # Round 2
        sk2, sk2_lbl = subkeys[1]
        ep2 = CryptoCore._sdes_permute(R1, CryptoCore.SDES_EP)
        xor2 = CryptoCore._sdes_xor(ep2, sk2)
        s0_2 = CryptoCore._sdes_sbox(xor2[:4], CryptoCore.SDES_S0)
        s1_2 = CryptoCore._sdes_sbox(xor2[4:], CryptoCore.SDES_S1)
        f2 = CryptoCore._sdes_permute(s0_2 + s1_2, CryptoCore.SDES_P4)
        L2, R2 = R1, CryptoCore._sdes_xor(L1, f2)
        pre_fp = R2 + L2

        steps = (
            AnalysisStep(
                index=1,
                phase="key",
                title=_t(lang, "أولًا: توليد المفتاحين الفرعيين (K1, K2)", "1. Subkey Generation (K1 & K2)"),
                explanation=_t(
                    lang,
                    f"تبديل P10 ينتج {p10} ثم نزيح النصفين 1 بت لتوليد K1={K1} ثم 2 بت لتوليد K2={K2}. "
                    + ("في التشفير الترتيب K1 ثم K2." if op == "encrypt" else "في فك التشفير نعكس الترتيب: K2 ثم K1."),
                    f"P10 produces {p10}; LS-1 yields K1={K1} and LS-2 yields K2={K2}. "
                    + ("Encryption uses (K1, K2)." if op == "encrypt" else "Decryption reverses order to (K2, K1)."),
                ),
                formula=f"P10={p10} -> K1={K1}, K2={K2} | order=({sk1_lbl}, {sk2_lbl})",
                input_focus=key,
                output_focus=f"K1={K1} | K2={K2}",
                intermediate="",
                visual_kind="sdes_round",
                visual_data={"stage": "keygen", "key": key, "p10": p10, "K1": K1, "K2": K2, "order": (sk1_lbl, sk2_lbl)},
            ),
            AnalysisStep(
                index=2,
                phase="prep",
                title=_t(lang, "ثانيًا: التبديل الابتدائي IP", "2. Initial Permutation (IP)"),
                explanation=_t(
                    lang,
                    f"إعادة ترتيب بتات الكتلة {pt} وفق جدول IP لتصبح {ip_block} ثم تقسيمها إلى نصفين: L0={L0} و R0={R0}.",
                    f"Permute 8-bit block {pt} using IP -> {ip_block}, then split into L0={L0} and R0={R0}.",
                ),
                formula=f"IP({pt}) = {ip_block} -> L0={L0}, R0={R0}",
                input_focus=pt,
                output_focus=f"L0={L0} | R0={R0}",
                intermediate=ip_block,
                visual_kind="sdes_round",
                visual_data={"stage": "ip", "pt": pt, "block": ip_block, "L": L0, "R": R0},
            ),
            AnalysisStep(
                index=3,
                phase="round",
                title=_t(lang, f"ثالثًا: الجولة الأولى (باستخدام {sk1_lbl})", f"3. Feistel Round 1 (using {sk1_lbl})"),
                explanation=_t(
                    lang,
                    f"نوسّع R0={R0} عبر EP إلى {ep1}، نجري XOR مع {sk1_lbl}={sk1} لنحصل على {xor1}، نمرره عبر S0/S1 و P4 لينتج F={f1}، ثم R1 = L0 ⊕ F = {R1} و L1 = R0 = {L1}.",
                    f"Expand R0={R0} via EP -> {ep1}, XOR with {sk1_lbl}={sk1} -> {xor1}, pass through S0/S1 & P4 -> F={f1}, giving R1 = L0⊕F = {R1} and L1 = R0 = {L1}.",
                ),
                formula=f"EP={ep1} ^ {sk1_lbl}={sk1} -> {xor1} -> S0={s0_1},S1={s1_1} -> P4={f1} | L1={L1}, R1={R1}",
                input_focus=f"L0={L0}, R0={R0}",
                output_focus=f"L1={L1}, R1={R1}",
                intermediate=L1 + R1,
                visual_kind="sdes_round",
                visual_data={
                    "stage": "round",
                    "round_num": 1,
                    "subkey_label": sk1_lbl,
                    "subkey": sk1,
                    "L_in": L0,
                    "R_in": R0,
                    "ep": ep1,
                    "xored": xor1,
                    "s0": s0_1,
                    "s1": s1_1,
                    "f_out": f1,
                    "L_out": L1,
                    "R_out": R1,
                },
            ),
            AnalysisStep(
                index=4,
                phase="round",
                title=_t(lang, f"رابعًا: التبديل والجولة الثانية ({sk2_lbl})", f"4. Swap & Feistel Round 2 ({sk2_lbl})"),
                explanation=_t(
                    lang,
                    f"نطبق دالة الجولة على R1={R1} مع {sk2_lbl}={sk2} فينتج F={f2}، ثم R2 = L1 ⊕ F = {R2} و L2 = R1 = {L2}، وقبل التبديل العكسي يكون الترتيب R2|L2 = {pre_fp}.",
                    f"Apply F on R1={R1} with {sk2_lbl}={sk2} -> F={f2}, then R2 = L1⊕F = {R2} and L2 = R1 = {L2}, giving pre-IP⁻¹ = R2|L2 = {pre_fp}.",
                ),
                formula=f"EP={ep2} ^ {sk2_lbl}={sk2} -> {xor2} -> S0={s0_2},S1={s1_2} -> P4={f2} | R2|L2={pre_fp}",
                input_focus=f"L1={L1}, R1={R1}",
                output_focus=f"R2|L2={pre_fp}",
                intermediate=pre_fp,
                visual_kind="sdes_round",
                visual_data={
                    "stage": "round",
                    "round_num": 2,
                    "subkey_label": sk2_lbl,
                    "subkey": sk2,
                    "L_in": L1,
                    "R_in": R1,
                    "ep": ep2,
                    "xored": xor2,
                    "s0": s0_2,
                    "s1": s1_2,
                    "f_out": f2,
                    "L_out": L2,
                    "R_out": R2,
                },
            ),
            AnalysisStep(
                index=5,
                phase="output",
                title=_t(lang, "خامسًا: التبديل العكسي IP⁻¹ والنتيجة", "5. Inverse Permutation IP⁻¹ & Output"),
                explanation=_t(
                    lang,
                    f"نطبق التبديل العكسي IP⁻¹ على {pre_fp} لنحصل على الكتلة النهائية {final_output} (8 بت).",
                    f"Apply IP⁻¹ to {pre_fp} to produce the final 8-bit block {final_output}.",
                ),
                formula=f"IP^-1({pre_fp}) = {final_output}",
                input_focus=pre_fp,
                output_focus=final_output,
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": pt, "prepared": ip_block, "final": final_output},
            ),
        )

        return AnalysisReport(
            cipher="SDES",
            operation=op,
            lang=lang,
            alphabet_mode="BIN",
            original_text=pt,
            prepared_text=ip_block,
            final_output=final_output,
            key_summary=(
                (_t(lang, "المفتاح (10 بت)", "Master Key"), key),
                ("K1", K1),
                ("K2", K2),
                (_t(lang, "ترتيب الجولات", "Order"), f"{sk1_lbl} → {sk2_lbl}"),
            ),
            overview=_t(
                lang,
                "تشفير كتلة 8 بت عبر جولتي Feistel بمفتاح 10 بت يُشتق منه K1 و K2.",
                "8-bit block cipher running two Feistel rounds using subkeys K1 and K2 derived from a 10-bit key.",
            ),
            steps=steps,
            truncated=False,
            total_items=len(steps),
        )

    # ------------------------------------------------------------------
    # 9. DES (16 Rounds)
    # ------------------------------------------------------------------
    @classmethod
    def _trace_des(cls, text: str, keys: list[Any], op: str, lang: str, final_output: str) -> AnalysisReport:
        key = str(keys[0]).replace(" ", "")
        pt = text.replace(" ", "")
        if len(pt) != 64 or not all(c in "01" for c in pt):
            raise ValueError("DES input must be 64 binary bits")
        round_keys = CryptoCore.des_keygen(key)
        used_pairs = (
            [(i + 1, round_keys[i], f"K{i + 1}") for i in range(16)]
            if op == "encrypt"
            else [(i + 1, round_keys[15 - i], f"K{16 - i}") for i in range(16)]
        )

        steps: list[AnalysisStep] = [
            AnalysisStep(
                index=1,
                phase="key",
                title=_t(lang, "أولًا: جدولة المفاتيح (PC-1 و PC-2)", "1. Key Schedule (PC-1 & PC-2)"),
                explanation=_t(
                    lang,
                    "يزيل PC-1 بتات التكافؤ الثمانية ليحول المفتاح من 64 بت إلى 56 بت، ثم تُنتج 16 جولة إزاحة وتبديل PC-2 ستة عشر مفتاحًا فرعيًا (48 بت لكل جولة). "
                    + ("التشفير يستخدم K1..K16." if op == "encrypt" else "فك التشفير يعكس الترتيب K16..K1."),
                    "PC-1 strips 8 parity bits (64 -> 56 bits), then 16 circular shifts + PC-2 produce 16 48-bit subkeys. "
                    + ("Encryption uses K1..K16." if op == "encrypt" else "Decryption reverses order K16..K1."),
                ),
                formula=f"64-bit -> PC-1 (56-bit) -> 16x PC-2 (48-bit) | {'K1..K16' if op == 'encrypt' else 'K16..K1'}",
                input_focus=f"{key[:16]}...",
                output_focus=f"K1={round_keys[0][:12]}...",
                intermediate="",
                visual_kind="des_round",
                visual_data={"stage": "keygen", "key": key, "first_k": used_pairs[0][1], "first_lbl": used_pairs[0][2], "operation": op},
            )
        ]

        ip_block = CryptoCore._des_permute(pt, CryptoCore.DES_IP)
        L = ip_block[:32]
        R = ip_block[32:]
        steps.append(
            AnalysisStep(
                index=2,
                phase="prep",
                title=_t(lang, "ثانيًا: التبديل الابتدائي IP (64 بت)", "2. Initial Permutation IP (64 bits)"),
                explanation=_t(
                    lang,
                    "إعادة ترتيب بتات الكتلة الـ 64 وفق جدول IP، ثم تقسيمها إلى نصف أيسر L0 (32 بت) ونصف أيمن R0 (32 بت).",
                    "Permute the 64-bit block via IP and split into 32-bit left half L0 and 32-bit right half R0.",
                ),
                formula=f"L0 = {L}\nR0 = {R}",
                input_focus=f"{int(pt, 2):016X}",
                output_focus=f"L0={int(L, 2):08X}, R0={int(R, 2):08X}",
                intermediate=f"{int(ip_block, 2):016X}",
                visual_kind="des_round",
                visual_data={"stage": "ip", "pt": pt, "ip_block": ip_block, "L": L, "R": R},
            )
        )

        for rnd, subkey, sk_lbl in used_pairs:
            L_prev, R_prev = L, R
            expanded = CryptoCore._des_permute(R_prev, CryptoCore.DES_E)
            xored = CryptoCore._des_xor(expanded, subkey)
            sboxed = CryptoCore._des_sbox_8(xored)
            f_out = CryptoCore._des_permute(sboxed, CryptoCore.DES_P)
            L = R_prev
            R = CryptoCore._des_xor(L_prev, f_out)
            steps.append(
                AnalysisStep(
                    index=len(steps) + 1,
                    phase="round",
                    title=_t(lang, f"الجولة {rnd} من 16 ({sk_lbl})", f"Round {rnd}/16 ({sk_lbl})"),
                    explanation=_t(
                        lang,
                        f"توسيع R{rnd-1} (32→48 بت) عبر E، ثم XOR مع {sk_lbl}، ثم تمرير الناتج إلى 8 صناديق S-Box (48→32 بت) وتبديل P لإنتاج F، وأخيرًا R{rnd} = L{rnd-1} ⊕ F.",
                        f"Expand R{rnd-1} (32->48) via E, XOR with {sk_lbl}, substitute via 8 S-Boxes (48->32) and P-box to form F, then R{rnd} = L{rnd-1} ⊕ F.",
                    ),
                    formula=f"L{rnd}=R{rnd-1}={int(L, 2):08X} | F={int(f_out, 2):08X} | R{rnd}={int(R, 2):08X}",
                    input_focus=f"L{rnd-1}={int(L_prev, 2):08X}, R{rnd-1}={int(R_prev, 2):08X}",
                    output_focus=f"L{rnd}={int(L, 2):08X}, R{rnd}={int(R, 2):08X}",
                    intermediate=f"{int(L + R, 2):016X}",
                    visual_kind="des_round",
                    visual_data={
                        "stage": "round",
                        "round_num": rnd,
                        "subkey_label": sk_lbl,
                        "subkey": subkey,
                        "L_in": L_prev,
                        "R_in": R_prev,
                        "expanded": expanded,
                        "xored": xored,
                        "sboxed": sboxed,
                        "f_out": f_out,
                        "L_out": L,
                        "R_out": R,
                    },
                )
            )

        pre_fp = R + L
        steps.append(
            AnalysisStep(
                index=len(steps) + 1,
                phase="output",
                title=_t(lang, "التبديل النهائي FP والنتيجة", "Final Permutation FP & Output"),
                explanation=_t(
                    lang,
                    f"عكس النصفين بعد الجولة 16 إلى R16|L16 ثم تطبيق التبديل النهائي FP لإنتاج الكتلة النهائية ({int(final_output, 2):016X} بالنظام الست عشري).",
                    f"Swap halves after Round 16 to R16|L16 and apply Final Permutation FP, yielding {int(final_output, 2):016X} (hex).",
                ),
                formula=f"FP(R16|L16) = 0x{int(final_output, 2):016X}",
                input_focus=f"0x{int(pre_fp, 2):016X}",
                output_focus=f"0x{int(final_output, 2):016X}",
                intermediate=final_output,
                visual_kind="summary",
                visual_data={"original": pt, "prepared": ip_block, "final": final_output},
            )
        )

        return AnalysisReport(
            cipher="DES",
            operation=op,
            lang=lang,
            alphabet_mode="BIN",
            original_text=pt,
            prepared_text=ip_block,
            final_output=final_output,
            key_summary=(
                (_t(lang, "المفتاح (Hex)", "Key (Hex)"), f"0x{int(key, 2):016X}"),
                (_t(lang, "البتات الفعالة", "Effective"), "56 / 64 bits"),
                (_t(lang, "الجولات", "Rounds"), "16 Feistel"),
                (_t(lang, "الناتج (Hex)", "Output (Hex)"), f"0x{int(final_output, 2):016X}"),
            ),
            overview=_t(
                lang,
                "تشفير كتلة 64 بت عبر 16 جولة فيستل (Feistel) بمفتاح فعلي 56 بت.",
                "64-bit block cipher executing 16 Feistel rounds with a 56-bit effective key.",
            ),
            steps=tuple(steps),
            truncated=False,
            total_items=len(steps),
        )
