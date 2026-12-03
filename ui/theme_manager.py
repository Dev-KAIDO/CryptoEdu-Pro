"""Theme definitions and selection for CryptoEdu Pro."""

from __future__ import annotations

from types import MappingProxyType


THEME_DEFINITIONS = {
    "Midnight": {
        "BG_DARK": "#0a0b10",
        "BG_CARD": "#13141f",
        "BG_SIDEBAR": "#08090e",
        "BG_CARD_HOVER": "#1f2133",
        "BG_ELEVATED": "#191b29",
        "BG_INPUT": "#181926",
        "BG_CODE": "#10111a",
        "BG_LINENUM": "#0b0c12",
        "BG_DISABLED": "#1c1d29",
        "PRIMARY": "#7c3aed",
        "PRIMARY_LIGHT": "#a78bfa",
        "PRIMARY_DARK": "#5b21b6",
        "PRIMARY_SUBTLE": "#231a3d",
        "ACCENT": "#f59e0b",
        "SECONDARY": "#06b6d4",
        "INFO": "#3b82f6",
        "INFO_LIGHT": "#60a5fa",
        "BORDER_COLOR": "#2b2d3e",
        "TEXT_WHITE": "#ffffff",
        "TEXT_LIGHT": "#e2e8f0",
        "TEXT_GRAY": "#94a3b8",
        "TEXT_MUTED": "#64748b",
        "TEXT_DISABLED": "#475569",
        "SUCCESS": "#10b981",
        "ERROR": "#ef4444",
        "WARNING": "#f59e0b",
        "WARNING_LIGHT": "#fbbf24",
        "SUCCESS_LIGHT": "#34d399",
        "ERROR_LIGHT": "#f87171",
        "PLAIN_BADGE": "#38bdf8",
        "CIPHER_BADGE": "#10b981",
        "KEY_BADGE": "#f59e0b",
    },
    "Ocean": {
        "BG_DARK": "#0b1120",
        "BG_CARD": "#121c30",
        "BG_SIDEBAR": "#080e1b",
        "BG_CARD_HOVER": "#1b2c48",
        "BG_ELEVATED": "#16243d",
        "BG_INPUT": "#172540",
        "BG_CODE": "#0e192b",
        "BG_LINENUM": "#09111f",
        "BG_DISABLED": "#1a2538",
        "PRIMARY": "#0ea5e9",
        "PRIMARY_LIGHT": "#38bdf8",
        "PRIMARY_DARK": "#0284c7",
        "PRIMARY_SUBTLE": "#0f2b42",
        "ACCENT": "#f59e0b",
        "SECONDARY": "#06b6d4",
        "INFO": "#3b82f6",
        "INFO_LIGHT": "#60a5fa",
        "BORDER_COLOR": "#1e3a5f",
        "TEXT_WHITE": "#ffffff",
        "TEXT_LIGHT": "#e2e8f0",
        "TEXT_GRAY": "#94a3b8",
        "TEXT_MUTED": "#64748b",
        "TEXT_DISABLED": "#475569",
        "SUCCESS": "#10b981",
        "ERROR": "#ef4444",
        "WARNING": "#f59e0b",
        "WARNING_LIGHT": "#fbbf24",
        "SUCCESS_LIGHT": "#34d399",
        "ERROR_LIGHT": "#f87171",
        "PLAIN_BADGE": "#38bdf8",
        "CIPHER_BADGE": "#10b981",
        "KEY_BADGE": "#f59e0b",
    },
    "Purple Haze": {
        "BG_DARK": "#0f0a1a",
        "BG_CARD": "#19122e",
        "BG_SIDEBAR": "#0a0714",
        "BG_CARD_HOVER": "#261a45",
        "BG_ELEVATED": "#20173a",
        "BG_INPUT": "#21183d",
        "BG_CODE": "#140f28",
        "BG_LINENUM": "#0d081e",
        "BG_DISABLED": "#221a38",
        "PRIMARY": "#a855f7",
        "PRIMARY_LIGHT": "#c084fc",
        "PRIMARY_DARK": "#7c3aed",
        "PRIMARY_SUBTLE": "#29184a",
        "ACCENT": "#f472b6",
        "SECONDARY": "#06b6d4",
        "INFO": "#3b82f6",
        "INFO_LIGHT": "#60a5fa",
        "BORDER_COLOR": "#2f2161",
        "TEXT_WHITE": "#ffffff",
        "TEXT_LIGHT": "#e2e8f0",
        "TEXT_GRAY": "#94a3b8",
        "TEXT_MUTED": "#64748b",
        "TEXT_DISABLED": "#52486b",
        "SUCCESS": "#10b981",
        "ERROR": "#ef4444",
        "WARNING": "#f59e0b",
        "WARNING_LIGHT": "#fbbf24",
        "SUCCESS_LIGHT": "#34d399",
        "ERROR_LIGHT": "#f87171",
        "PLAIN_BADGE": "#38bdf8",
        "CIPHER_BADGE": "#10b981",
        "KEY_BADGE": "#f59e0b",
    },
    "Emerald": {
        "BG_DARK": "#0a1210",
        "BG_CARD": "#12201c",
        "BG_SIDEBAR": "#08100e",
        "BG_CARD_HOVER": "#1a3329",
        "BG_ELEVATED": "#162a23",
        "BG_INPUT": "#182d26",
        "BG_CODE": "#0e1915",
        "BG_LINENUM": "#0a1410",
        "BG_DISABLED": "#182822",
        "PRIMARY": "#10b981",
        "PRIMARY_LIGHT": "#34d399",
        "PRIMARY_DARK": "#059669",
        "PRIMARY_SUBTLE": "#123026",
        "ACCENT": "#f59e0b",
        "SECONDARY": "#06b6d4",
        "INFO": "#3b82f6",
        "INFO_LIGHT": "#60a5fa",
        "BORDER_COLOR": "#1d4534",
        "TEXT_WHITE": "#ffffff",
        "TEXT_LIGHT": "#e2e8f0",
        "TEXT_GRAY": "#94a3b8",
        "TEXT_MUTED": "#64748b",
        "TEXT_DISABLED": "#4b6359",
        "SUCCESS": "#10b981",
        "ERROR": "#ef4444",
        "WARNING": "#f59e0b",
        "WARNING_LIGHT": "#fbbf24",
        "SUCCESS_LIGHT": "#34d399",
        "ERROR_LIGHT": "#f87171",
        "PLAIN_BADGE": "#38bdf8",
        "CIPHER_BADGE": "#10b981",
        "KEY_BADGE": "#f59e0b",
    },
}


class ThemeManager:
    """Own available themes and validate theme changes outside the main window."""

    def __init__(self, default_name="Midnight"):
        self._themes = MappingProxyType({
            name: MappingProxyType(dict(colors)) for name, colors in THEME_DEFINITIONS.items()
        })
        self._current_name = default_name
        self.select(default_name)

    @property
    def names(self):
        return tuple(self._themes)

    @property
    def current_name(self):
        return self._current_name

    @property
    def current(self):
        return self._themes[self._current_name]

    def select(self, name):
        if name not in self._themes:
            raise ValueError(f"Unknown theme: {name}")
        self._current_name = name
        return self.current

    def get(self, name):
        try:
            return self._themes[name]
        except KeyError:
            raise ValueError(f"Unknown theme: {name}") from None
