<div align="center">

<a href="#-the-three-cryptographic-pillars">
  <img src="docs/assets/hero-banner.jpg" alt="CryptoEdu Pro — Interactive Cryptography Lab" width="100%" />
</a>

<br /><br />

<img src="docs/assets/typing-subtitle.svg" alt="9 Ciphers • Arabic & English (28/26) • Step-by-Step Lab • 4 Cyber Themes" width="880" />

<br /><br />

<!-- Language Switcher -->
<p>
  <a href="README.md"><img src="https://img.shields.io/badge/Language-🇺🇸_English-7c3aed?style=for-the-badge" alt="English README" /></a>
  <a href="README.ar.md"><img src="https://img.shields.io/badge/اللغة-🇸🇦_العربية-f59e0b?style=for-the-badge&labelColor=0c1222" alt="Arabic README" /></a>
</p>

<!-- Live Status & Tech Badges -->
<p>
  <a href="https://github.com/Dev-KAIDO/CryptoEdu-Pro/actions"><img src="https://img.shields.io/github/actions/workflow/status/Dev-KAIDO/CryptoEdu-Pro/ci.yml?branch=main&style=flat-square&logo=githubactions&logoColor=white&label=CI%20%26%20Build" alt="GitHub Actions CI" /></a>
  <img src="https://img.shields.io/badge/Version-0.1.0-7c3aed?style=flat-square" alt="Version 0.1.0" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/UI-CustomTkinter_5.2%2B-06b6d4?style=flat-square" alt="CustomTkinter" />
  <img src="https://img.shields.io/badge/Tests-53_Cases_%287_Suites%29-10b981?style=flat-square" alt="53 Tests" />
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Dev-KAIDO/CryptoEdu-Pro?style=flat-square&color=f59e0b" alt="MIT License" /></a>
  <a href="https://github.com/Dev-KAIDO/CryptoEdu-Pro/stargazers"><img src="https://img.shields.io/github/stars/Dev-KAIDO/CryptoEdu-Pro?style=flat-square&logo=github" alt="GitHub Stars" /></a>
</p>

<!-- Quick Anchor Navigation -->
<p>
  <a href="#-the-three-cryptographic-pillars"><b>🔐 Ciphers</b></a> •
  <a href="#-core-features"><b>✨ Features</b></a> •
  <a href="#-cyber-theme-studio"><b>🎨 Themes</b></a> •
  <a href="#-architecture--workflow"><b>🏗️ Architecture</b></a> •
  <a href="#-quick-start"><b>🚀 Quick Start</b></a> •
  <a href="#-testing--packaging"><b>🧪 Tests & Build</b></a>
</p>

</div>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

> [!WARNING]
> **Educational Lab Only:** CryptoEdu Pro implements classic and simplified educational ciphers (`Caesar`, `S-DES`, small-prime `RSA`, etc.) to teach mathematical intuition and algorithm mechanics. **Never use these algorithms to protect real production secrets or sensitive data.**

**CryptoEdu Pro** is a bilingual (**Arabic / English**, **RTL / LTR**) desktop cryptography learning studio built with **Python** and **CustomTkinter**. Instead of acting like a black-box converter, it links **practical encryption**, **step-by-step visual analysis**, and **annotated Python source code** side by side — with native support for **both 28-letter Arabic and 26-letter English** classical cryptography.

---

## 🔐 The Three Cryptographic Pillars

<div align="center">
  <img src="docs/assets/cipher-pillars.jpg" alt="Classical Ciphers, Public-Key & Exchange, and Block Ciphers" width="100%" />
</div>

<br />

All **9 interactive algorithms** are centrally declared in [`core/registry.py`](core/registry.py) and executed through the GUI-independent [`CryptoOperationService`](core/service.py):

| Category | Algorithm | Key / Parameters | Educational Focus | Arabic Text Support |
| :---: | :--- | :--- | :--- | :---: |
| 🏛️ **Classical** | **Caesar** | Integer shift `key` (`1–25`) | Modular alphabet shifting (`mod 26` / `mod 28`) | ✅ Native (`28` letters) |
| 🏛️ **Classical** | **Affine** | Coprime `m` & offset `k` | Linear modular mapping `(m·x + k) mod N` & inverse | ✅ Native (`28` letters) |
| 🏛️ **Classical** | **Vigenère** | Keyword (`KEY` / Arabic) | Polyalphabetic periodic key shifts | ✅ Native (`28` letters) |
| 🏛️ **Classical** | **Playfair** | Matrix keyword (`SECRET`) | Digraph substitution via `5×5` / Arabic grid | ✅ Native |
| 🏛️ **Classical** | **Hill** | `4` chars (`HILL`) or `4` ints | Invertible `2×2` matrix multiplication `mod N` | ✅ Native (numeric key) |
| 🔑 **Public-Key** | **Diffie-Hellman** | Primes `p`, base `g`, secrets `a, b` | Shared secret exchange over insecure channels | 🌐 Bilingual errors |
| 🔑 **Public-Key** | **RSA (Educational)** | Primes `p, q` & exponent `e` | Modular exponentiation, Euler totient & private key `d` | 🌐 Bilingual errors |
| 🧱 **Block** | **S-DES** | `10-bit` binary key (`8-bit` block) | Key schedule (`P10`/`P8`), `IP`, `EP`, `S-Boxes`, `FK` | `0/1` Binary |
| 🧱 **Block** | **DES** | `64-bit` key (`56` effective bits) | Full 16-round Feistel network (`PC-1`/`PC-2`/`S-Boxes`) | `0/1` Binary |

<details>
<summary><b>🌙 Native Arabic Cryptography & Orthographic Normalization (<code>core/alphabet.py</code>)</b></summary>

When input contains Arabic script, CryptoEdu Pro automatically switches classical ciphers to the **28-letter Arabic alphabet** (`ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي`) using `mod 28`:

- **Smart Normalization:** Unifies `أ إ آ ٱ → ا`, `ة → ه`, and `ى → ي` so encryption/decryption round-trips stay consistent.
- **Preserves Formatting:** Standalone hamza (`ء`), spaces, numbers, and punctuation pass through untouched.
- **Bidirectional Desktop Rendering:** Uses [`fix_bidi`](core/textutils.py) to display Arabic strings cleanly inside Tkinter/CustomTkinter widgets.

</details>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

## ✨ Core Features

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🧪 Practical Encryption Lab</h3>
      <ul>
        <li><b>Dynamic Key Forms:</b> Key input fields, widths, hints, and defaults update automatically from <code>core/registry.py</code>.</li>
        <li><b>One-Click Quick Test:</b> Pre-fills verified sample inputs and keys for every cipher to experiment immediately.</li>
        <li><b>Workflow Helpers:</b> Instant result swap (encrypt → decrypt verification), clipboard copy, file load/save, and live character counter.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🎞️ Step-by-Step Visual Analysis</h3>
      <ul>
        <li><b>Interactive Walkthroughs:</b> Traces each transformation stage (character indices, matrix math, Feistel rounds, or modular exponentiation).</li>
        <li><b>Bilingual Explanations:</b> Guided analysis cards loaded cleanly from <code>i18n/analysis.json</code> in Arabic or English.</li>
        <li><b>Math + Intuition:</b> Bridges formulas like <code>(m·x + k) mod N</code> and binary S-Box lookups with live user inputs.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>💻 Side-by-Side Code Explorer</h3>
      <ul>
        <li><b>Clean Educational Code:</b> Displays readable, commented Python implementations from <code>core/education.py</code> (separated from runtime engine).</li>
        <li><b>IDE-Style Viewer:</b> Dark code panel with line numbers, color-coded visual accents, and one-click copy.</li>
        <li><b>Learn by Inspection:</b> Compare mathematical steps directly against clean Python functions.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>⚡ Responsive & Modular Engine</h3>
      <ul>
        <li><b>Non-Blocking Worker Thread:</b> <code>CryptoController</code> executes operations asynchronously and drops stale late results via job IDs.</li>
        <li><b>Strict Input Guards:</b> Enforces length limits (<code>100,000</code> chars; <code>1,000</code> for educational RSA) and prime bounds (<code>≤ 1,000,000</code>).</li>
        <li><b>Single-Source Managers:</b> Dedicated <code>ThemeManager</code> (immutable palettes) and <code>LanguageManager</code> (AR/EN + RTL/LTR).</li>
      </ul>
    </td>
  </tr>
</table>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

## 🎨 Cyber Theme Studio

CryptoEdu Pro ships with **4 curated dark themes** managed immutably in [`ui/theme_manager.py`](ui/theme_manager.py) (`MappingProxyType` palettes):

<div align="center">
  <img src="docs/assets/themes-showcase.svg" alt="CryptoEdu Pro Themes: Midnight, Ocean, Purple Haze, Emerald" width="100%" />
</div>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

## 🏗️ Architecture & Workflow

The codebase cleanly separates UI views, state/threading orchestration, language/theme managers, and pure cryptographic logic (`core/service.py` has **zero GUI dependencies**):

```mermaid
flowchart LR
  subgraph UI["CustomTkinter Views (ui/)"]
    SIDE["Sidebar + Theme & Lang Switch"]
    TAB1["Crypto View"]
    TAB2["Visual Analysis View"]
    TAB3["Code Explorer View"]
  end

  subgraph CTRL["State & Async Orchestration (core/)"]
    STATE["AppState"]
    WORKER["CryptoController (Single Worker + Job Cancellation)"]
    REG["Algorithm Registry (9 Specs)"]
  end

  subgraph ENGINE["Pure Cryptographic & I18N Layer"]
    SVC["CryptoOperationService (Validation & Limits)"]
    ALGO["CryptoCore + Arabic/Latin Alphabet"]
    EDU["EducationCatalog + i18n/analysis.json"]
  end

  SIDE --> STATE
  TAB1 --> WORKER
  WORKER --> SVC --> ALGO
  REG --> TAB1 & SVC
  TAB2 --> EDU & ALGO
  TAB3 --> EDU
```

<details>
<summary><b>📂 Repository Structure (Annotated)</b></summary>

```text
CryptoEdu-Pro/
├── .github/workflows/ci.yml   # GitHub Actions: Ruff, compileall, unittest, xvfb smoke, PyInstaller
├── core/
│   ├── algorithms.py          # CryptoCore implementations (9 ciphers + Arabic/Latin support)
│   ├── alphabet.py            # 28-letter Arabic & 26-letter Latin tables + normalization
│   ├── app_state.py           # Centralized application state container
│   ├── controller.py          # Async worker controller with stale-job cancellation
│   ├── education.py           # Commented educational source code snippets
│   ├── registry.py            # Declarative AlgorithmSpec & KeyFieldSpec metadata
│   ├── service.py             # GUI-free CryptoOperationService with input/prime guards
│   └── textutils.py           # Bidirectional text helper (fix_bidi)
├── docs/
│   ├── assets/                # Hero banner, 3-pillars art, theme showcase & animated SVGs
│   └── cryptoedu-icon.png     # Application icon asset
├── i18n/analysis.json         # Bilingual step-by-step analysis definitions (AR / EN)
├── tests/                     # 7 unit & GUI smoke test suites (53 test cases)
├── tools/benchmark.py         # Dependency-free cipher performance benchmark script
├── ui/                        # CustomTkinter mixins, ThemeManager, LanguageManager & styles
├── CHANGELOG.md               # Release & architectural refactoring history
├── CryptoEdu.spec             # PyInstaller executable build specification
├── main.py                    # Application entry point (CryptoApp)
├── pyproject.toml             # Project metadata, Ruff lint config & pytest discovery
└── requirements.txt           # Runtime dependencies (customtkinter, pyperclip)
```

</details>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+**
- **Tkinter** (included with Python on Windows; on Linux install `python3-tk`)

### Installation & Launch

```bash
# 1. Clone the repository
git clone https://github.com/Dev-KAIDO/CryptoEdu-Pro.git
cd CryptoEdu-Pro

# 2. Create & activate a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # Linux / macOS

# 3. Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. Run CryptoEdu Pro
python main.py
```

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

## 🧪 Testing & Packaging

```bash
# Run all unit tests (51 unit tests + 2 display-gated UI smoke tests)
python -m unittest discover -s tests -v

# Run UI smoke tests headless on Linux (used in CI)
xvfb-run --auto-servernum python -m unittest tests.test_ui_smoke -v

# Lint & syntax check
ruff check .
python -m compileall -q .

# Benchmark cipher execution speed
python tools/benchmark.py

# Build standalone executable via PyInstaller
pyinstaller --clean --noconfirm CryptoEdu.spec
```

<details>
<summary><b>✅ Test Suite Breakdown (7 Files · 53 Cases) & Roadmap</b></summary>

| Test File | Coverage |
| :--- | :--- |
| `tests/test_algorithms.py` | Round-trips, known vectors (`DES`/`S-DES`), Arabic classical ciphers & validation rejections |
| `tests/test_registry.py` | Metadata order, service parity & default key execution |
| `tests/test_service.py` | Input limits, prime bounds, key parsing & error handling |
| `tests/test_controller.py` | Single-worker concurrency lock & stale-job cancellation |
| `tests/test_theme_manager.py` | Immutable theme palettes (`Midnight`, `Ocean`, `Purple Haze`, `Emerald`) |
| `tests/test_language_manager.py` | AR/EN localization, `fix_bidi` formatting & RTL/LTR direction |
| `tests/test_ui_smoke.py` | End-to-end GUI navigation, Quick Test & Code View (runs under `xvfb-run` in CI) |

**Planned Next Steps:**
- Add modern authenticated/stream ciphers (**AES** & **ChaCha20**) for educational comparison.
- Provide downloadable instructor worksheets and classroom exercises.

</details>

---

<div align="center">

<p>
  <b>Crafted with 🔐 by <a href="https://github.com/Dev-KAIDO">Dev-KAIDO (Mr.Kaido)</a></b> • Released under the <a href="LICENSE"><b>MIT License</b></a> • <a href="CHANGELOG.md"><b>Changelog</b></a>
</p>

<sub>If CryptoEdu Pro helped you learn or teach cryptography, consider giving it a ⭐</sub>

</div>
