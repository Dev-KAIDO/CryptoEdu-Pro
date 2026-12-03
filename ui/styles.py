# ui/styles.py
"""ملف الثيمات والألوان الموحدة للتطبيق"""

class AppColors:
    """ألوان التطبيق الرئيسية"""
    # الألوان الأساسية - تصميم عصري
    PRIMARY = "#6366f1"           # نيلي
    PRIMARY_LIGHT = "#818cf8"     # نيلي فاتح
    PRIMARY_DARK = "#4338ca"      # نيلي داكن
    PRIMARY_DARKER = "#312e81"    # نيلي داكن جداً
    
    SECONDARY = "#06b6d4"         # سماوي
    SECONDARY_LIGHT = "#22d3ee"   # سماوي فاتح
    
    ACCENT = "#f59e0b"            # ذهبي
    ACCENT_LIGHT = "#fbbf24"      # ذهبي فاتح
    
    PURPLE = "#a855f7"            # بنفسجي
    PINK = "#ec4899"              # وردي
    
    # ألوان الخلفية
    BG_DARK = "#0f172a"           # خلفية داكنة
    BG_CARD = "#1e293b"           # خلفية البطاقات
    BG_CARD_HOVER = "#334155"     # خلفية البطاقات عند التمرير
    BG_INPUT = "#1e293b"          # خلفية حقول الإدخال
    BG_SIDEBAR = "#0f172a"        # خلفية الشريط الجانبي
    
    # ألوان النصوص
    TEXT_WHITE = "#ffffff"
    TEXT_LIGHT = "#e2e8f0"
    TEXT_GRAY = "#94a3b8"
    TEXT_MUTED = "#64748b"
    
    # ألوان الحالة
    SUCCESS = "#10b981"           # أخضر
    SUCCESS_LIGHT = "#34d399"
    ERROR = "#ef4444"             # أحمر
    ERROR_LIGHT = "#f87171"
    WARNING = "#f59e0b"           # أصفر
    WARNING_LIGHT = "#fbbf24"
    INFO = "#3b82f6"              # أزرق
    
    # ألوان التشفير
    ENCRYPT_COLOR = "#10b981"     # أخضر للتشفير
    DECRYPT_COLOR = "#f59e0b"     # أصفر لفك التشفير
    COPY_COLOR = "#6366f1"        # نيلي للنسخ
    CLEAR_COLOR = "#ef4444"       # أحمر للمسح
    
    # ألوان الكود
    CODE_KEYWORD = "#c084fc"      # بنفسجي للكلمات المحجوزة
    CODE_FUNCTION = "#22d3ee"     # سماوي للدوال
    CODE_STRING = "#34d399"       # أخضر للنصوص
    CODE_COMMENT = "#64748b"      # رمادي للتعليقات
    CODE_NUMBER = "#fbbf24"       # ذهبي للأرقام
    CODE_OPERATOR = "#f472b6"     # وردي للعمليات
    
    # التدرجات
    GRADIENT_START = "#6366f1"
    GRADIENT_END = "#a855f7"
    
    # الحدود
    BORDER_COLOR = "#334155"
    BORDER_FOCUS = "#6366f1"
    
    # الظل
    SHADOW = "#000000"

class AppFonts:
    """إعدادات الخطوط الموحدة للتطبيق (عربي/إنجليزي + خط برمجي للشيفرات)"""
    UI_FAMILY = "Segoe UI"
    MONO_FAMILY = "Cascadia Code"

    # العناوين
    HERO_TITLE = (UI_FAMILY, 24, "bold")
    TITLE_AR = (UI_FAMILY, 22, "bold")
    TITLE_EN = (UI_FAMILY, 22, "bold")
    SECTION_TITLE = (UI_FAMILY, 16, "bold")
    CARD_TITLE = (UI_FAMILY, 14, "bold")

    # النصوص والبطاقات
    SUBTITLE_AR = (UI_FAMILY, 14, "normal")
    SUBTITLE_EN = (UI_FAMILY, 14, "normal")
    BODY = (UI_FAMILY, 13, "normal")
    BODY_BOLD = (UI_FAMILY, 13, "bold")
    BODY_AR = (UI_FAMILY, 13, "normal")
    BODY_EN = (UI_FAMILY, 13, "normal")

    # الأزرار
    BUTTON = (UI_FAMILY, 13, "bold")
    BUTTON_SMALL = (UI_FAMILY, 12, "bold")
    BUTTON_LARGE = (UI_FAMILY, 15, "bold")

    # الخطوط البرمجية للأكواد والمعادلات والبتات
    CODE = (MONO_FAMILY, 12, "normal")
    CODE_BOLD = (MONO_FAMILY, 12, "bold")
    CODE_SMALL = (MONO_FAMILY, 11, "normal")
    CODE_SMALL_BOLD = (MONO_FAMILY, 11, "bold")
    CODE_LARGE = (MONO_FAMILY, 14, "normal")
    CODE_LARGE_BOLD = (MONO_FAMILY, 14, "bold")
    MONO = ("Consolas", 12, "normal")

    # النصوص الصغيرة والتسميات
    CAPTION = (UI_FAMILY, 11, "normal")
    CAPTION_BOLD = (UI_FAMILY, 11, "bold")
    SMALL = (UI_FAMILY, 11, "normal")
    SMALL_BOLD = (UI_FAMILY, 11, "bold")
    MICRO = (UI_FAMILY, 10, "normal")
    MICRO_BOLD = (UI_FAMILY, 10, "bold")

    # للأرقام والإحصائيات
    STAT_NUMBER = (UI_FAMILY, 22, "bold")
    STAT_LABEL = (UI_FAMILY, 11, "normal")


class AppSizes:
    """الأحجام والمسافات الموحدة"""
    SIDEBAR_WIDTH = 280
    BUTTON_HEIGHT = 42
    BUTTON_HEIGHT_SMALL = 34
    INPUT_HEIGHT = 130
    CARD_RADIUS = 12
    BUTTON_RADIUS = 10
    PADDING_SMALL = 8
    PADDING_MEDIUM = 16
    PADDING_LARGE = 24
    PADDING_XLARGE = 32

class AppAnimations:
    """التأثيثات الحركية"""
    HOVER_SCALE = 1.02
    CLICK_SCALE = 0.98
    TRANSITION_SPEED = 200
