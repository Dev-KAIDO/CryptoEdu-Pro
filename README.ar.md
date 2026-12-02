<div align="center">

<a href="#-الركائز-التشفيرية-الثلاث">
  <img src="docs/assets/hero-banner.jpg" alt="CryptoEdu Pro — مختبر تعلم التشفير التفاعلي" width="100%" />
</a>

<br /><br />

<img src="docs/assets/typing-subtitle-ar.svg" alt="9 خوارزميات تشفير • عربي وإنجليزي • تحليل بصري متدرج • 4 ثيمات داكنة" width="880" />

<br /><br />

<!-- محوّل اللغة -->
<p>
  <a href="README.ar.md"><img src="https://img.shields.io/badge/اللغة-🇸🇦_العربية-f59e0b?style=for-the-badge&labelColor=0c1222" alt="النسخة العربية" /></a>
  <a href="README.md"><img src="https://img.shields.io/badge/Language-🇺🇸_English-7c3aed?style=for-the-badge" alt="English README" /></a>
</p>

<!-- شارات الحالة والتقنيات -->
<p>
  <a href="https://github.com/Dev-KAIDO/CryptoEdu-Pro/actions"><img src="https://img.shields.io/github/actions/workflow/status/Dev-KAIDO/CryptoEdu-Pro/ci.yml?branch=main&style=flat-square&logo=githubactions&logoColor=white&label=CI%20%26%20Build" alt="GitHub Actions CI" /></a>
  <img src="https://img.shields.io/badge/الإصدار-0.1.0-7c3aed?style=flat-square" alt="Version 0.1.0" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/الواجهة-CustomTkinter_5.2%2B-06b6d4?style=flat-square" alt="CustomTkinter" />
  <img src="https://img.shields.io/badge/الاختبارات-53_اختبار_%287_ملفات%29-10b981?style=flat-square" alt="53 Tests" />
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Dev-KAIDO/CryptoEdu-Pro?style=flat-square&color=f59e0b" alt="MIT License" /></a>
  <a href="https://github.com/Dev-KAIDO/CryptoEdu-Pro/stargazers"><img src="https://img.shields.io/github/stars/Dev-KAIDO/CryptoEdu-Pro?style=flat-square&logo=github" alt="GitHub Stars" /></a>
</p>

<!-- تنقل سريع -->
<p>
  <a href="#-الركائز-التشفيرية-الثلاث"><b>🔐 الخوارزميات</b></a> •
  <a href="#-المميزات-الرئيسية"><b>✨ المميزات</b></a> •
  <a href="#-استوديو-الثيمات-الداكنة"><b>🎨 الثيمات</b></a> •
  <a href="#-المعمارية-وتدفق-العمل"><b>🏗️ المعمارية</b></a> •
  <a href="#-التشغيل-السريع"><b>🚀 التشغيل</b></a> •
  <a href="#-الاختبارات-والبناء"><b>🧪 الاختبارات</b></a>
</p>

</div>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

<div dir="rtl">

> [!WARNING]
> **مختبر تعليمي فقط:** ينفذ **CryptoEdu Pro** خوارزميات كلاسيكية وتعليمية مبسطة (`Caesar`، `S-DES`، و `RSA` بأعداد أولية صغيرة) بهدف شرح الرياضيات وآلية العمل خطوة بخطوة. **لا تستخدم هذه الخوارزميات لحماية بيانات أو أسرار حقيقية.**

**CryptoEdu Pro** هو تطبيق سطح مكتب تعليمي ثنائي اللغة (**العربية / الإنجليزية** مع دعم **RTL / LTR**) لتعلّم خوارزميات التشفير الكلاسيكية والحديثة، مبني بلغة **Python** وواجهة **CustomTkinter**. يربط التطبيق بين **التشفير العملي** و**التحليل البصري المتدرج** و**شرح الكود المصدري الموثّق** جنباً إلى جنب — مع دعم فعلي لتشفير **النصوص العربية (28 حرفاً) والإنجليزية (26 حرفاً)** في الخوارزميات الكلاسيكية.

---

## 🔐 الركائز التشفيرية الثلاث

</div>

<div align="center">
  <img src="docs/assets/cipher-pillars.jpg" alt="الخوارزميات الكلاسيكية، المفتاح العام وتبادل المفاتيح، وتشفير الكتل" width="100%" />
</div>

<br />

<div dir="rtl">

جميع الخوارزميات التسع (`9`) معرّفة مركزياً في [`core/registry.py`](core/registry.py) وتُنفذ عبر طبقة الخدمة المستقلة [`CryptoOperationService`](core/service.py):

| الفئة | الخوارزمية | المفاتيح / المعاملات | الهدف التعليمي | دعم النص العربي |
| :---: | :--- | :--- | :--- | :---: |
| 🏛️ **كلاسيكي** | **Caesar** | إزاحة رقمية `key` (`1–25`) | فهم الإزاحة المعيارية (`mod 26` / `mod 28`) | ✅ أصلي (`28` حرفاً) |
| 🏛️ **كلاسيكي** | **Affine** | معامل ضرب `m` وإزاحة `k` | الدالة الخطية `(m·x + k) mod N` والمعكوس الضربي | ✅ أصلي (`28` حرفاً) |
| 🏛️ **كلاسيكي** | **Vigenère** | كلمة مفتاح (`KEY` / عربي) | الإزاحة المتعددة الدورية حسب الحرف | ✅ أصلي (`28` حرفاً) |
| 🏛️ **كلاسيكي** | **Playfair** | كلمة مفتاح للمصفوفة | تشفير الأزواج عبر مصفوفة `5×5` أو شبكة عربية | ✅ أصلي |
| 🏛️ **كلاسيكي** | **Hill** | `4` أحرف (`HILL`) أو `4` أرقام | ضرب المصفوفات القابلة للعكس `2×2` مع `mod N` | ✅ أصلي (مفتاح رقمي) |
| 🔑 **مفتاح عام** | **Diffie-Hellman** | أولي `p`، أساس `g`، أسرار `a, b` | تبادل مفتاح مشترك عبر قناة غير آمنة | 🌐 أخطاء ثنائية اللغة |
| 🔑 **مفتاح عام** | **RSA (تعليمي)** | أعداد أولية `p, q` وأس `e` | التشفير غير المتماثل ودالة أويلر والمفتاح الخاص `d` | 🌐 أخطاء ثنائية اللغة |
| 🧱 **كتلي** | **S-DES** | مفتاح `10-bit` (كتلة `8-bit`) | توليد المفاتيح (`P10`/`P8`) وصناديق التعويض `S-Boxes` | `0/1` ثنائي |
| 🧱 **كتلي** | **DES** | مفتاح `64-bit` (`56` بت فعال) | شبكة Feistel الكاملة من 16 جولة (`PC-1`/`PC-2`) | `0/1` ثنائي |

<details>
<summary><b>🌙 التشفير العربي الأصلي وتطبيع الحروف (<code>core/alphabet.py</code>)</b></summary>

عند إدخال نص عربي، ينتقل محرك الخوارزميات الكلاسيكية تلقائياً إلى **الأبجدية العربية المعيارية ذات 28 حرفاً** (`ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي`) بحساب `mod 28`:

- **تطبيع ذكي:** يوحّد `أ إ آ ٱ ← ا`، `ة ← ه`، و `ى ← ي` لضمان نجاح فك التشفير بدقة.
- **حفظ التنسيق:** تمر الهمزة المنفصلة (`ء`) والفراغات والأرقام وعلامات الترقيم دون تشويه.
- **عرض ثنائي الاتجاه:** يستخدم [`fix_bidi`](core/textutils.py) لضبط اتجاه النصوص العربية داخل عناصر الواجهة.

</details>

</div>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

<div dir="rtl">

## ✨ المميزات الرئيسية

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🧪 مختبر التشفير العملي</h3>
      <ul>
        <li><b>حقول مفاتيح ديناميكية:</b> تتبدل الخانات والحدود والقيم الافتراضية تلقائياً من <code>core/registry.py</code> حسب الخوارزمية.</li>
        <li><b>اختبار سريع بضغطة زر:</b> يعبئ زر <b>Quick Test</b> نصاً ومفتاحاً جاهزاً ومجرباً لكل خوارزمية فوراً.</li>
        <li><b>أدوات إنتاجية:</b> نقل النتيجة للمدخل للتحقق العكسي، نسخ، حفظ وقراءة من ملف، وعدّاد أحرف حي.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🎞️ التحليل البصري خطوة بخطوة</h3>
      <ul>
        <li><b>تتبع مراحل الخوارزمية:</b> عرض فهارس الحروف، حسابات المصفوفات، جولات Feistel، والأسس المعيارية.</li>
        <li><b>شروحات ثنائية اللغة:</b> قراءة خطوات الشرح المنظمة من <code>i18n/analysis.json</code> بالعربية أو الإنجليزية.</li>
        <li><b>ربط المعادلات بالنتيجة:</b> تحويل كل خطوة رياضية مثل <code>(m·x + k) mod N</code> إلى بطاقة بصرية واضحة.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>💻 مستعرض الكود التعليمي</h3>
      <ul>
        <li><b>كود بايثون موثّق:</b> يعرض تنفيذ كل خوارزمية من <code>core/education.py</code> مع تعليقات تعليمية مفصلة (بمعزل عن محرك التشغيل).</li>
        <li><b>محرر داكن بأرقام الأسطر:</b> بطاقة كود مصممة بوضوح مع ترقيم الأسطر وزر نسخ فوري.</li>
        <li><b>التعلم بالمقارنة:</b> ربط التطبيق العملي والتحليل الرياضي بالسطر البرمجي الفعلي.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>⚡ بنية متجاوبة ومنظمة</h3>
      <ul>
        <li><b>تنفيذ غير حاجب للواجهة:</b> يدير <code>CryptoController</code> العمليات في خيط عمل مستقل ويلغي النتائج المتأخرة عبر معرّف المهمة.</li>
        <li><b>حماية المدخلات:</b> فرض حدود الطول (<code>100,000</code> حرف، و<code>1,000</code> لـ RSA التعليمي) وحدود الأعداد الأولية (<code>≤ 1,000,000</code>).</li>
        <li><b>مديرو لغة وثيمات معزولون:</b> <code>ThemeManager</code> بلوحات ألوان غير قابلة للتعديل، و<code>LanguageManager</code> لدعم AR/EN وRTL/LTR.</li>
      </ul>
    </td>
  </tr>
</table>

</div>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

<div dir="rtl">

## 🎨 استوديو الثيمات الداكنة

يضم التطبيق **4 ثيمات داكنة احترافية** مدارة مركزياً وغير قابلة للتغيير العشوائي في [`ui/theme_manager.py`](ui/theme_manager.py):

</div>

<div align="center">
  <img src="docs/assets/themes-showcase.svg" alt="ثيمات CryptoEdu Pro الأربع: Midnight و Ocean و Purple Haze و Emerald" width="100%" />
</div>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

<div dir="rtl">

## 🏗️ المعمارية وتدفق العمل

يفصل المشروع واجهات CustomTkinter عن حالة التطبيق وخيط التنفيذ وعن محرك التشفير الخالص (`core/service.py` خالٍ تماماً من أي اعتماد على الواجهة):

</div>

<div dir="ltr">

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

</div>

<div dir="rtl">

<details>
<summary><b>📂 هيكل ملفات المشروع</b></summary>

<div dir="ltr">

```text
CryptoEdu-Pro/
├── .github/workflows/ci.yml   # تكامل مستمر: Ruff، compileall، unittest، xvfb smoke، PyInstaller
├── core/
│   ├── algorithms.py          # تنفيذ الخوارزميات التسع مع دعم العربية والإنجليزية
│   ├── alphabet.py            # الأبجدية العربية (28) واللاتينية (26) وقواعد التطبيع
│   ├── app_state.py           # حاوية حالة التطبيق المركزية
│   ├── controller.py          # منسق الخيط الخلفي وإلغاء المهام المتأخرة
│   ├── education.py           # الأكواد التعليمية المشروحة للعرض
│   ├── registry.py            # السجل المركزي لمواصفات الخوارزميات وحقول المفاتيح
│   ├── service.py             # خدمة التشغيل المستقلة والتحقق من الحدود
│   └── textutils.py           # معالجة اتجاه النصوص الثنائية (fix_bidi)
├── docs/
│   ├── assets/                # البنر الرئيسي، لوحة الركائز، بطاقة الثيمات، ورسوم SVG
│   └── cryptoedu-icon.png     # أيقونة التطبيق
├── i18n/analysis.json         # خطوات التحليل البصري ثنائي اللغة (AR / EN)
├── tests/                     # 7 ملفات اختبار (53 حالة اختبار وحدة وواجهة)
├── tools/benchmark.py         # أداة قياس سرعة الخوارزميات
├── ui/                        # واجهات CustomTkinter ومديرو الثيمات واللغات والأنماط
├── CHANGELOG.md               # سجل التغييرات والتطوير
├── CryptoEdu.spec             # إعداد بناء ملف التنفيذ عبر PyInstaller
├── main.py                    # نقطة تشغيل التطبيق (CryptoApp)
├── pyproject.toml             # إعدادات المشروع و Ruff و pytest
└── requirements.txt           # المكتبات المطلوبة (customtkinter, pyperclip)
```

</div>

</details>

</div>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

<div dir="rtl">

## 🚀 التشغيل السريع

### المتطلبات
- **Python 3.10+**
- **Tkinter** (مدمج مع Python على Windows؛ على Linux يُثبّت عبر `python3-tk`)

### التثبيت والتشغيل

</div>

<div dir="ltr">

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

</div>

<p align="center">
  <img src="docs/assets/cyber-divider.svg" alt="" width="100%" />
</p>

<div dir="rtl">

## 🧪 الاختبارات والبناء

</div>

<div dir="ltr">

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

</div>

<div dir="rtl">

<details>
<summary><b>✅ تفاصيل منظومة الاختبارات (7 ملفات · 53 حالة) والخطط القادمة</b></summary>

| ملف الاختبار | نطاق الفحص |
| :--- | :--- |
| `tests/test_algorithms.py` | التشفير العكسي، متجهات `DES`/`S-DES` القياسية، العربية الكلاسيكية ورفض المدخلات الخاطئة |
| `tests/test_registry.py` | تطابق السجل المركزي مع طبقة الخدمة والقيم الافتراضية |
| `tests/test_service.py` | حدود الطول والأعداد الأولية وتحليل المفاتيح |
| `tests/test_controller.py` | قفل العملية الواحدة وإلغاء النتائج المتأخرة |
| `tests/test_theme_manager.py` | ثبات لوحات الألوان (`Midnight`, `Ocean`, `Purple Haze`, `Emerald`) |
| `tests/test_language_manager.py` | التبديل بين AR/EN ودالة `fix_bidi` واتجاه RTL/LTR |
| `tests/test_ui_smoke.py` | اختبار دخاني للتنقل والاختبار السريع وعرض الكود (يعمل تحت `xvfb-run` في CI) |

**خطط التطوير القادمة:**
- إضافة خوارزميات حديثة (**AES** و **ChaCha20**) للمقارنة التعليمية.
- إعداد أوراق عمل وأدلة تطبيقية للمدرسين والطلاب.

</details>

---

</div>

<div align="center">

<p>
  <b>صُنع بـ 🔐 بواسطة <a href="https://github.com/Dev-KAIDO">Dev-KAIDO (Mr.Kaido)</a></b> • مرخّص برخصة <a href="LICENSE"><b>MIT</b></a> • <a href="CHANGELOG.md"><b>سجل التغييرات</b></a>
</p>

<sub>إذا ساعدك CryptoEdu Pro في تعلم أو تدريس التشفير، ادعم المستودع بنجمة ⭐</sub>

</div>
