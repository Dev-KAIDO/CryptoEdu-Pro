# -*- coding: utf-8 -*-
"""
Directional text utilities for mixed Arabic/Latin/numbers content.

Problem: When Arabic text contains embedded English words, numbers, or code
(e.g. "المفتاح يجب أن يكون 10 بت ثنائي (مثل 1010110011)"), the bidirectional
algorithm can reorder characters in confusing ways due to LTR/RTL mixing.

Solution: Insert LEFT-TO-RIGHT MARK (LRM, U+200E) BEFORE each LTR run.
LRM is a zero-width invisible character that forces the following LTR
content to be treated as left-to-right by the bidi algorithm.
"""
import re

# Match maximal runs of characters that belong together as LTR (Latin/digits/math/parentheses)
# so enclosed symbols like "(ASCII A)", "E(x)=(m·x+k)", "mod 26", or "L → O" never split/flip.

_LTR_RUN = re.compile(
    r'(?:\([A-Za-z0-9][A-Za-z0-9\s\u0021-\u002f\u003a-\u0040\u005b-\u0060\u007b-\u007e'
    r'\u00b0\u00b1\u00b2\u00b3\u00b5\u00b7\u00d7\u00f7\u2190-\u21ff]*\))'
    r'|(?:[A-Za-z0-9][A-Za-z0-9\u0020\u0021-\u002f\u003a-\u0040\u005b-\u0060\u007b-\u007e'
    r'\u00b0\u00b1\u00b2\u00b3\u00b5\u00b7\u00d7\u00f7\u2190-\u21ff]*[A-Za-z0-9\)\]])'
    r'|[A-Za-z0-9]'
)

_ARABIC_RANGE = re.compile(r'[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufe70-\ufeff]')

# RLM / LRM marks supported natively by Windows Tkinter Uniscribe without glyph boxes
LRM = '\u200e'
RLM = '\u200f'


def fix_bidi(text):
    """Wrap embedded LTR runs with LRM and bound Arabic strings with RLM.

    Pure ASCII/English strings are returned untouched. Idempotent when re-applied.
    """
    if not text:
        return text
    if not _ARABIC_RANGE.search(text):
        return text
    if text.startswith(RLM) and text.endswith(RLM):
        return text
    out = _LTR_RUN.sub(lambda m: LRM + m.group(0) + LRM, text)
    return RLM + out + RLM


def fix_bidi_if_arabic(text, lang):
    """Only apply bidi fix if lang is AR."""
    if lang == "AR":
        return fix_bidi(text)
    return text
