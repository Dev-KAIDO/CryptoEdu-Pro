# CryptoEdu Pro

<div align="center">
  <img src="https://placehold.co/1000x300?text=CryptoEdu+Pro+Hero+Banner" alt="CryptoEdu Pro Banner" width="1000"/>
</div>

<!-- Animated preview of the UI (replace with real GIF) -->
<div align="center">
  <img src="https://placehold.co/800x450?text=UI+Demo+GIF" alt="UI Demo GIF" width="800"/>
</div>

---

## Badges

[![GitHub Workflow Status](https://img.shields.io/github/actions/workflow/status/Dev-KAIDO/CryptoEdu-Pro/ci.yml?branch=main&style=flat-square&logo=github-actions&label=CI)](https://github.com/Dev-KAIDO/CryptoEdu-Pro/actions)
[![License: MIT](https://img.shields.io/github/license/Dev-KAIDO/CryptoEdu-Pro?style=flat-square)](https://github.com/Dev-KAIDO/CryptoEdu-Pro/blob/main/LICENSE)
[![Stars](https://img.shields.io/github/stars/Dev-KAIDO/CryptoEdu-Pro?style=flat-square&logo=github)](https://github.com/Dev-KAIDO/CryptoEdu-Pro/stargazers)
[![Repo Size](https://img.shields.io/github/repo-size/Dev-KAIDO/CryptoEdu-Pro?style=flat-square&logo=github)](https://github.com/Dev-KAIDO/CryptoEdu-Pro)

---

## 📚 نظرة عامة

**CryptoEdu Pro** هو تطبيق سطح مكتب تعليمي يدمج واجهة رسومية مبنية على **CustomTkinter** مع شروحات عربية‑إنجليزية لتعلم خوارزميات التشفير خطوة بخطوة. يمكنك اختيار خوارزمية، إدخال النص أو البتات، ومشاهدة النتائج مع **تحليل بصري تدرجي** يعرض كل مرحلة داخل الخوارزمية.

---

## ✨ المميزات

- 🖼️ **واجهة متعددة اللغات** (العربية / الإنجليزية) مع دعم RTL/LTR.
- 🎞️ **تحليل بصري تدرجي** لكل خوارزمية مع رسوم بيانية مبدئية.
- 🎨 **ثيمات متعددة** (Midnight, Ocean, Emerald, Purple Haze).
- 📸 **معرض لقطات الشاشة** للميزات (placeholder below).
- 🛠️ **شارات CI/CD** وعرض حالة الاختبارات.
- 📊 **مخطط Mermeid** يوضح تدفق الاستخدام (see below).
- 📦 **ثلاثيات متقدمة**: نسخة محلية، ملفات اعتماد، وثائق عربية.

---

## 📊 مخطط تدفق الاستخدام

```mermaid
flowchart TD
    A[Start Application] --> B{Select Algorithm}
    B --> C[Enter Plaintext / Ciphertext]
    B --> D[Enter Keys / Parameters]
    C --> E[Press Encrypt / Decrypt]
    D --> E
    E --> F[Show Result]
    F --> G[Visual Analysis (Step‑by‑Step)]
    G --> H[View Source Code & Explanation]
    H --> I[Quick Test / Reset]
    I --> A
```

---

## 📷 معرض لقطات الشاشة (placeholders)

<div align="center">
  <img src="https://placehold.co/800x450?text=واجهة+التطبيق" alt="App UI" width="800"/>
</div>

<div align="center">
  <img src="https://placehold.co/800x450?text=تحليل+الخطوات" alt="Step‑by‑step analysis" width="800"/>
</div>

---

## 📦 الخوارزميات المدعومة

| الخوارزمية | النوع | هدف التعليمي |
|------------|-------|---------------|
| Caesar | استبدال بسيط | فهم إزاحة الحروف |
| Affine | استبدال رياضي | فهم دالة `(m·x + k) mod 26` |
| Vigenère | استبدال متعدد | فهم المفتاح الدوري |
| Playfair | استبدال أزواج | فهم مصفوفة 5×5 |
| Hill | تشفير بالمصفوفات | فهم ضرب المصفوفات modulo 26 |
| Diffie‑Hellman | تبادل مفاتيح | فهم إنشاء مفتاح مشترك |
| RSA (تعليمي) | تشفير غير متماثل | فهم المفاتيح العامة والخاصة |
| S‑DES | تشفير كتلي مبسط | فهم الجولات والمفاتيح الفرعية |
| DES (تعليمي) | تشفير كتلي | دراسة Feistel وجولات المبدلات |

---

## 💻 متطلبات التشغيل

- **Python 3.10+**
- **Tkinter** (موجود عادةً مع Python على Windows؛ على Linux/macOS قد تحتاج `python3‑tk`)
- الاعتماديات في `requirements.txt`:
  ```text
  customtkinter>=5.2.0
  pyperclip
  ```

---

## ⚙️ التثبيت والبدء

```bash
# استنساخ المستودع
git clone https://github.com/Dev-KAIDO/CryptoEdu-Pro.git
cd CryptoEdu-Pro

# إنشاء بيئة افتراضية (مستحسن)
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # Linux/macOS

# تثبيت الاعتماديات
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# تشغيل التطبيق
python main.py
```

---

## 🎮 كيفية الاستخدام

1. **اختر خوارزمية** من الشريط الجانبي.
2. **أدخل النص** أو **البتات** حسب الخوارزمية.
3. **حدد المفاتيح** أو القيم المطلوبة.
4. اضغط **تشفير** أو **فك تشفير**.
5. اضغط **تحليل** لمشاهدة تدفق العملية خطوة‑بخطوة.
6. انتقل إلى تبويب **شرح الكود** لقراءة التنفيذ مع التعليقات.
7. جرّب **Quick Test** لتعبئة مثال جاهز تلقائيًا.

---

## 🚀 خطط التطوير المستقبلية

- إضافة دعم **AES** و **ChaCha20**.
- دليل **تدريس** للمعلمين مع أوراق عمل جاهزة.
- تحسين وضع **Dark Mode** قابل للتخصيص.
- توثيق متعدد اللغات (إنجليزي‑فرنسي‑صيني).

---

## 🤝 المساهمة

المشروع مفتوح المصدر؛ نرحب بالمساهمات! يرجى قراءة [قواعد المساهمة](CONTRIBUTING.md) قبل إرسال Pull Request.

---

## 📄 الرخصة

مرخص تحت **MIT License** – راجع ملف [LICENSE](LICENSE) للمزيد من التفاصيل.

---

<p align="center">
  <img src="https://placehold.co/600x150?text=Powered+by+CryptoEdu+Pro" alt="Powered by CryptoEdu Pro"/>
</p>
