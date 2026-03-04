"""
config.py - Prenatal Skrining Tizimi uchun to'liq konfiguratsiya
Foydalanuvchi rollari va IP manzillar bo'yicha chegaralash qo'shilgan
KENGAYTIRILGAN VERSIYA (5 xil metod, eksport turlari)
"""

import os
from pathlib import Path
from typing import Dict, List, Any, Optional

# ============================================================================
# ASOSIY KONSTANTALAR
# ============================================================================

# Baza yo'li
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
EXPORTS_DIR = BASE_DIR / "exports"
BACKUPS_DIR = BASE_DIR / "backups"
LOGS_DIR = BASE_DIR / "logs"
DOCUMENTS_DIR = BASE_DIR / "documents"
CHAT_DATA_DIR = DATA_DIR / "chat"
TAGS_DATA_DIR = DATA_DIR / "tags"
PATIENT_DATA_DIR = DATA_DIR / "patients"

# Avtomat papkalarni yaratish
def create_directories() -> None:
    """Zarur papkalarni yaratish"""
    directories = [
        DATA_DIR, REPORTS_DIR, EXPORTS_DIR, BACKUPS_DIR, LOGS_DIR,
        DOCUMENTS_DIR, CHAT_DATA_DIR, TAGS_DATA_DIR, PATIENT_DATA_DIR
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

create_directories()

# Ma'lumotlar bazasi yo'li
DB_PATH = DATA_DIR / "prenatal.db"
DB_BACKUP_PATH = BACKUPS_DIR / "prenatal_backup.db"

# Chat bazalari
CHAT_DB_PATH = CHAT_DATA_DIR / "chat.db"
AUDIO_CHAT_DB_PATH = CHAT_DATA_DIR / "audio_chat.db"
NETWORK_CHAT_DB_PATH = CHAT_DATA_DIR / "network_chat.db"

# Teglar bazasi
TAGS_DB_PATH = TAGS_DATA_DIR / "tags.db"

# ============================================================================
# FOYDALANUVCHI ROLLARI VA RUXSATLAR
# ============================================================================

# Lokal ishlash rejimi (True - IP tekshirilmaydi, False - IP tekshiriladi)
LOCAL_DEBUG_MODE = False  # Tarmoqda ishlash uchun False qilib qo'ying!

# Foydalanuvchi rollari
USER_ROLES = {
    "admin": "Administrator",
    "viewer": "Ko'ruvchi",
    "geneticist": "Genetika shifokori",
    "gynecologist": "Akusher-ginekolog"
}

# Rollar bo'yicha ruxsatlar
ROLE_PERMISSIONS = {
    "admin": {
        "can_view": True,
        "can_add": True,
        "can_edit": True,
        "can_delete": True,
        "can_export": True,
        "can_import": True,
        "can_manage_users": True,
        "can_manage_settings": True,
        "can_view_all_pages": True,
        "can_manage_backup": True,
        "can_manage_districts": True,
        "can_manage_hospitals": True,
        "can_manage_tags": True,
        "can_delete_comments": True,
        "can_send_audio": True,
        "can_create_rooms": True,
        "can_calculate_risk": True,
        "can_validate_results": True,
        "can_print_reports": True,
        "can_export_all_formats": True
    },
    "geneticist": {
        "can_view": True,
        "can_add": True,
        "can_edit": True,
        "can_delete": False,
        "can_export": True,
        "can_import": False,
        "can_manage_users": False,
        "can_manage_settings": False,
        "can_view_all_pages": True,
        "can_manage_backup": False,
        "can_manage_districts": False,
        "can_manage_hospitals": False,
        "can_manage_tags": True,
        "can_delete_comments": False,
        "can_send_audio": True,
        "can_create_rooms": False,
        "can_calculate_risk": True,
        "can_validate_results": True,
        "can_print_reports": True,
        "can_export_all_formats": True
    },
    "gynecologist": {
        "can_view": True,
        "can_add": True,
        "can_edit": True,
        "can_delete": False,
        "can_export": True,
        "can_import": False,
        "can_manage_users": False,
        "can_manage_settings": False,
        "can_view_all_pages": True,
        "can_manage_backup": False,
        "can_manage_districts": False,
        "can_manage_hospitals": False,
        "can_manage_tags": True,
        "can_delete_comments": False,
        "can_send_audio": True,
        "can_create_rooms": False,
        "can_calculate_risk": True,
        "can_validate_results": False,
        "can_print_reports": True,
        "can_export_all_formats": False  # PDF va Excel ruxsat, JSON yo'q
    },
    "viewer": {
        "can_view": True,
        "can_add": False,
        "can_edit": False,
        "can_delete": False,
        "can_export": True,
        "can_import": False,
        "can_manage_users": False,
        "can_manage_settings": False,
        "can_view_all_pages": True,
        "can_manage_backup": False,
        "can_manage_districts": False,
        "can_manage_hospitals": False,
        "can_manage_tags": False,
        "can_delete_comments": False,
        "can_send_audio": True,
        "can_create_rooms": False,
        "can_calculate_risk": False,
        "can_validate_results": False,
        "can_print_reports": False,
        "can_export_all_formats": False
    }
}

# Kompyuterlarni ro'yxatdan o'tkazish
AUTHORIZED_COMPUTERS = {
    "admin-pc": {
        "name": "Admin kompyuteri",
        "ip_address": "10.10.2.179",
        "role": "admin",
        "description": "Asosiy admin kompyuteri - to'liq huquqlar"
    },
    "geneticist-pc": {
        "name": "Genetika shifokori",
        "ip_address": "10.10.3.170",
        "role": "geneticist",
        "description": "Genetika shifokori - xavf hisoblash huquqi"
    },
    "gynecologist-pc-1": {
        "name": "Ginekolog 1",
        "ip_address": "10.10.2.176",
        "role": "gynecologist",
        "description": "Akusher-ginekolog"
    },
    "gynecologist-pc-2": {
        "name": "Ginekolog 2",
        "ip_address": "10.10.2.182",
        "role": "gynecologist",
        "description": "Akusher-ginekolog"
    },
    "viewer-pc": {
        "name": "Ko'ruvchi",
        "ip_address": "10.10.2.185",
        "role": "viewer",
        "description": "Ko'ruvchi kompyuteri - faqat ko'rish"
    }
}

# IP manzillar ro'yxati (main.py da IP tanlash uchun)
IP_SELECTION_OPTIONS = {
    "Admin (10.10.2.179)": {
        "ip": "10.10.2.179",
        "role": "admin",
        "name": "Admin kompyuteri"
    },
    "Genetika shifokori (10.10.3.170)": {
        "ip": "10.10.3.170",
        "role": "geneticist",
        "name": "Genetika shifokori"
    },
    "Ginekolog 1 (10.10.2.176)": {
        "ip": "10.10.2.176",
        "role": "gynecologist",
        "name": "Ginekolog 1"
    },
    "Ginekolog 2 (10.10.2.182)": {
        "ip": "10.10.2.182",
        "role": "gynecologist",
        "name": "Ginekolog 2"
    },
    "Ko'ruvchi (10.10.2.185)": {
        "ip": "10.10.2.185",
        "role": "viewer",
        "name": "Ko'ruvchi kompyuteri"
    }
}

# Ruxsat berilmagan kompyuterlar uchun xabar
UNAUTHORIZED_ACCESS_MESSAGE = """
🚫 **Ruxsat berilmagan kompyuter!**

Bu kompyuterdan tizimga kirish uchun ruxsatingiz yo'q.
Iltimos, admin bilan bog'laning.

**Kompyuter IP:** {}
**Sana:** {}

Tizimga kirish uchun quyidagi IP manzillardan biridan ulaning:
- Admin: 10.10.2.179
- Genetik: 10.10.3.170
- Ginekolog: 10.10.2.176, 10.10.2.182
- Ko'ruvchi: 10.10.2.185
"""

# ============================================================================
# TUMANLAR VA HUDUDLAR
# ============================================================================

DISTRICTS = [
    "Olmazor", "Bektemir", "Mirzo-Ulug'bek", "Sergeli", "Chilonzor",
    "Yashnobod", "Yunusobod", "Shayxontohur", "Yakkasaroy", "Qo'yliqchi",
    "Uchtepa", "Boshqa"
]

HOSPITALS = [
    "Respublika Perinatal Markazi", "1-Shahar Klinik Shifoxonasi",
    "2-Shahar Klinik Shifoxonasi", "Genetika Markazi", "Xususiy Klinika"
]

GENDERS = ["Ayol", "Erkak"]

# ============================================================================
# PRENATAL TEST MA'LUMOTLARI
# ============================================================================

# Test turlari
TEST_TYPES = ["PAPP-A", "hCG (beta)", "AFP", "uE3", "Inhibin A", "Kombinatsiyalangan"]

# Xavf darajalari
RISK_LEVELS = {
    "HIGH": "YUQORI XAVF",
    "MEDIUM": "O'RTA XAVF",
    "LOW": "PAST XAVF",
    "NONE": "XAVF YO'Q"
}

# 1-trimestr markerlari
TRIMESTER1_MARKERS = {
    "PAPP-A": {"min_mom": 0.4, "max_mom": 2.5, "unit": "mIU/ml"},
    "hCG": {"min_mom": 0.4, "max_mom": 2.5, "unit": "mIU/ml"},
    "NT": {"min_mm": 1.0, "max_mm": 2.5, "unit": "mm"}
}

# 2-trimestr markerlari
TRIMESTER2_MARKERS = {
    "AFP": {"min_mom": 0.5, "max_mom": 2.0, "unit": "ng/ml"},
    "hCG": {"min_mom": 0.4, "max_mom": 2.5, "unit": "mIU/ml"},
    "uE3": {"min_mom": 0.5, "max_mom": 2.0, "unit": "ng/ml"},
    "Inhibin A": {"min_mom": 0.5, "max_mom": 2.5, "unit": "pg/ml"}
}

# Xavf chegaralari
RISK_THRESHOLDS = {
    "down_syndrome": {"high": 1/100, "medium": 1/250, "low": 1/1000},
    "edwards_syndrome": {"high": 1/100, "medium": 1/250, "low": 1/1000},
    "patau_syndrome": {"high": 1/100, "medium": 1/250, "low": 1/1000},
    "turner_syndrome": {"high": 1/100, "medium": 1/250, "low": 1/1000},
    "klinefelter_syndrome": {"high": 1/5000, "medium": 1/10000, "low": 1/20000},
    "ntd": {"high": 1/100, "medium": 1/250, "low": 1/1000}
}

# ============================================================================
# TIL KONFIGURATSIYASI
# ============================================================================

MONTHS_UZ = {
    1: "Yanvar", 2: "Fevral", 3: "Mart", 4: "Aprel",
    5: "May", 6: "Iyun", 7: "Iyul", 8: "Avgust",
    9: "Sentabr", 10: "Oktabr", 11: "Noyabr", 12: "Dekabr"
}

WEEKDAYS_UZ = {
    0: "Dushanba", 1: "Seshanba", 2: "Chorshanba",
    3: "Payshanba", 4: "Juma", 5: "Shanba", 6: "Yakshanba"
}

MESSAGES = {
    "success_save": "✅ Ma'lumotlar muvaffaqiyatli saqlandi!",
    "error_save": "❌ Ma'lumotlarni saqlashda xatolik!",
    "success_delete": "✅ Ma'lumotlar muvaffaqiyatli o'chirildi!",
    "error_delete": "❌ Ma'lumotlarni o'chirishda xatolik!",
    "validation_error": "❌ Majburiy maydonlarni to'ldiring!",
    "no_data": "🔍 Ma'lumotlar topilmadi",
    "loading": "⏳ Yuklash...",
    "saving": "💾 Saqlash...",
    "permission_denied": "🚫 Bu amalni bajarish uchun ruxsatingiz yo'q!",
    "risk_calculated": "🤖 Xavf muvaffaqiyatli hisoblandi!",
    "risk_error": "❌ Xavfni hisoblashda xatolik!",
    "export_success": "📥 Ma'lumotlar muvaffaqiyatli eksport qilindi!",
    "print_success": "🖨️ Pechatga tayyorlandi!",
}

# ============================================================================
# DASTUR KONFIGURATSIYASI
# ============================================================================

APP_NAME = "Prenatal Skrining Ma'lumotlar Bazasi"
APP_VERSION = "3.0.0"  # Yangi versiya
APP_DESCRIPTION = "Prenatal skrining tahlillari va xavf guruhlarini aniqlash tizimi (5 xil metod bilan)"
APP_AUTHOR = "Tibbiyot Texnologiyalari Markazi"
APP_YEAR = "2024"

DEFAULT_LANGUAGE = "uz"
DATE_FORMAT = "%d.%m.%Y"
DATETIME_FORMAT = "%d.%m.%Y %H:%M"
DECIMAL_SEPARATOR = ","
THOUSANDS_SEPARATOR = "."

DATE_FORMATS = {
    "uz": "%d.%m.%Y",
    "en": "%Y-%m-%d",
    "db": "%Y-%m-%d",
    "display": "%d %B, %Y",
    "time": "%H:%M",
    "datetime": "%d.%m.%Y %H:%M",
}

ITEMS_PER_PAGE = 50
AUTO_REFRESH_INTERVAL = 0
ENABLE_BACKUP = True
BACKUP_DAYS = 7
EXPORT_FORMATS = ["excel", "csv", "pdf", "json"]
MAX_FILE_SIZE_MB = 10
MAX_AUDIO_DURATION = 30
MAX_CHAT_HISTORY = 500

# ============================================================================
# RANG SXEMASI
# ============================================================================

COLOR_SCHEME = {
    "primary": "#667eea",
    "secondary": "#764ba2",
    "success": "#4CAF50",
    "danger": "#f44336",
    "warning": "#ff9800",
    "info": "#2196F3",
    "light": "#f8f9fa",
    "dark": "#343a40",
    "background": "#f5f7fa",
    "card_bg": "#ffffff",
    "input_border": "#e0e0e0",
    "input_focus": "#667eea",
    "table_header": "#667eea",
    "table_row_hover": "rgba(102, 126, 234, 0.05)",
    "shadow_light": "rgba(0,0,0,0.05)",
    "shadow_medium": "rgba(0,0,0,0.1)",
    "admin": "#f39c12",
    "geneticist": "#9c27b0",
    "gynecologist": "#3498db",
    "viewer": "#95a5a6",
    "online": "#2ecc71",
    "offline": "#95a5a6",
    "risk_high": "#f44336",
    "risk_medium": "#ff9800",
    "risk_low": "#4CAF50",
    "risk_none": "#2196F3",
    "fmf": "#667eea",
    "prisca": "#4CAF50",
    "lifecycle": "#ff9800",
    "astraia": "#9c27b0",
    "ai_2023": "#f44336"
}

# ============================================================================
# TIZIM KONFIGURATSIYASI
# ============================================================================

SYSTEM_MODE = "production"
SYSTEM_API_VERSION = "v1"
SYSTEM_MAX_UPLOAD_SIZE = MAX_FILE_SIZE_MB * 1024 * 1024
SYSTEM_TIMEZONE = "Asia/Tashkent"
SYSTEM_ENCODING = "utf-8"
SYSTEM_AUTO_REFRESH_INTERVAL = AUTO_REFRESH_INTERVAL

# ============================================================================
# AI XAVF HISOBLASH KONFIGURATSIYASI (KENGAYTIRILGAN)
# ============================================================================

AI_RISK_CONFIG = {
    "enabled": True,
    "default_method": "FMF",
    "available_methods": ["FMF", "PRISCA", "LifeCycle", "Astraia", "AI_2023"],
    "age_correction": True,
    "weight_correction": True,
    "ethnicity_correction": True,
    "smoking_correction": True,
    "ivf_correction": True,
    "default_age_risk": {
        "25": 1/895,
        "30": 1/585,
        "35": 1/275,
        "40": 1/85,
        "45": 1/30
    },
    "ethnicity_factors": {
        "O'zbek": {"papp": 1.0, "hcg": 1.0, "afp": 1.0, "nt": 1.0, "ue3": 1.0, "inhibin_a": 1.0},
        "Qozoq": {"papp": 0.96, "hcg": 1.04, "afp": 0.97, "nt": 1.02, "ue3": 0.97, "inhibin_a": 0.98},
        "Qirg'iz": {"papp": 0.97, "hcg": 1.03, "afp": 0.98, "nt": 1.01, "ue3": 0.98, "inhibin_a": 0.99},
        "Tojik": {"papp": 0.98, "hcg": 1.02, "afp": 0.99, "nt": 1.01, "ue3": 0.98, "inhibin_a": 0.99},
        "Turkman": {"papp": 0.99, "hcg": 1.01, "afp": 1.00, "nt": 1.00, "ue3": 1.00, "inhibin_a": 1.01},
        "Rus": {"papp": 1.05, "hcg": 0.95, "afp": 1.02, "nt": 0.98, "ue3": 1.00, "inhibin_a": 1.02},
        "Boshqa": {"papp": 1.0, "hcg": 1.0, "afp": 1.0, "nt": 1.0, "ue3": 1.0, "inhibin_a": 1.0}
    },
    "method_colors": {
        "FMF": "#667eea",
        "PRISCA": "#4CAF50",
        "LifeCycle": "#ff9800",
        "Astraia": "#9c27b0",
        "AI_2023": "#f44336"
    }
}

# ============================================================================
# EKSPORT KONFIGURATSIYASI (YANGI)
# ============================================================================

EXPORT_CONFIG = {
    "pdf": {
        "enabled": True,
        "page_size": "A4",
        "orientation": "portrait",
        "fonts": {"uz": "DejaVuSans", "en": "Helvetica"},
        "logo_path": "assets/logo.png",
        "footer_text": "Prenatal Skrining Tizimi © 2024"
    },
    "excel": {
        "enabled": True,
        "max_rows": 10000,
        "include_charts": True
    },
    "csv": {
        "enabled": True,
        "delimiter": ";",
        "encoding": "utf-8-sig"
    },
    "json": {
        "enabled": True,
        "indent": 2,
        "ensure_ascii": False
    }
}

# ============================================================================
# FILTR KONFIGURATSIYASI
# ============================================================================

FILTER_DEFAULT_DATE_RANGE = 30
FILTER_ENABLE_QUICK_FILTERS = True
FILTER_ENABLE_SEARCH_SUGGESTIONS = True
FILTER_MAX_SUGGESTIONS = 10
FILTER_SEARCH_DEBOUNCE_MS = 300

QUICK_FILTERS = [
    {"label": "Bugun", "days": 0},
    {"label": "So'nggi 7 kun", "days": 7},
    {"label": "So'nggi 30 kun", "days": 30},
    {"label": "So'nggi 90 kun", "days": 90},
    {"label": "Bu oy", "days": "month"},
    {"label": "O'tgan oy", "days": "last_month"},
    {"label": "Bu yil", "days": "year"},
    {"label": "Yuqori xavf", "risk": "high"},
    {"label": "O'rta xavf", "risk": "medium"},
    {"label": "FMF metodi", "method": "FMF"},
    {"label": "PRISCA metodi", "method": "PRISCA"},
]

# ============================================================================
# CHAT KONFIGURATSIYASI
# ============================================================================

CHAT_CONFIG = {
    "max_message_length": 1000,
    "max_audio_duration": MAX_AUDIO_DURATION,
    "max_history": MAX_CHAT_HISTORY,
    "online_timeout": 300,
    "default_room": "Umumiy",
    "enable_audio": True,
    "enable_files": True,
    "allowed_file_types": [".jpg", ".png", ".pdf", ".docx", ".xlsx"],
    "max_file_size": 10 * 1024 * 1024
}

# ============================================================================
# TEGLAR KONFIGURATSIYASI
# ============================================================================

DEFAULT_TAGS = [
    {"name": "yuqori xavf 🔴", "color": "#f44336"},
    {"name": "o'rta xavf 🟡", "color": "#ff9800"},
    {"name": "past xavf 🟢", "color": "#4CAF50"},
    {"name": "FMF metodi 🧬", "color": "#667eea"},
    {"name": "PRISCA metodi 📊", "color": "#4CAF50"},
    {"name": "LifeCycle metodi 🔬", "color": "#ff9800"},
    {"name": "Astraia metodi 🇩🇪", "color": "#9c27b0"},
    {"name": "AI 2023 🤖", "color": "#f44336"},
    {"name": "qayta tekshirish kerak ⚠️", "color": "#ff6b6b"},
    {"name": "genetika konsultatsiyasi 👨‍⚕️", "color": "#9c27b0"},
    {"name": "NIPT tavsiya etiladi 🔬", "color": "#2196F3"},
    {"name": "invaziv diagnostika 🏥", "color": "#f44336"},
    {"name": "kuzatuvda 🏠", "color": "#ff9800"},
    {"name": "muddatli tekshirish 📅", "color": "#4a90e2"},
    {"name": "tug'ilgan ✅", "color": "#4CAF50"}
]

# ============================================================================
# BARCHA KONFIGURATSIYALARNI BIRTA SO'ZLIKKA TO'PLASH
# ============================================================================

APP_CONFIG = {
    # Asosiy ma'lumotlar
    "name": APP_NAME,
    "version": APP_VERSION,
    "description": APP_DESCRIPTION,
    "author": APP_AUTHOR,
    "year": APP_YEAR,
    
    # Sozlamalar
    "default_language": DEFAULT_LANGUAGE,
    "date_format": DATE_FORMAT,
    "datetime_format": DATETIME_FORMAT,
    "decimal_separator": DECIMAL_SEPARATOR,
    "thousands_separator": THOUSANDS_SEPARATOR,
    "items_per_page": ITEMS_PER_PAGE,
    "auto_refresh_interval": AUTO_REFRESH_INTERVAL,
    "enable_backup": ENABLE_BACKUP,
    "backup_days": BACKUP_DAYS,
    "export_formats": EXPORT_FORMATS,
    "max_file_size_mb": MAX_FILE_SIZE_MB,
    "max_audio_duration": MAX_AUDIO_DURATION,
    
    # Yo'llar
    "base_dir": str(BASE_DIR),
    "data_dir": str(DATA_DIR),
    "reports_dir": str(REPORTS_DIR),
    "exports_dir": str(EXPORTS_DIR),
    "backups_dir": str(BACKUPS_DIR),
    "logs_dir": str(LOGS_DIR),
    "documents_dir": str(DOCUMENTS_DIR),
    "chat_data_dir": str(CHAT_DATA_DIR),
    "tags_data_dir": str(TAGS_DATA_DIR),
    "patient_data_dir": str(PATIENT_DATA_DIR),
    "db_path": str(DB_PATH),
    "db_backup_path": str(DB_BACKUP_PATH),
    "chat_db_path": str(CHAT_DB_PATH),
    "audio_chat_db_path": str(AUDIO_CHAT_DB_PATH),
    "network_chat_db_path": str(NETWORK_CHAT_DB_PATH),
    "tags_db_path": str(TAGS_DB_PATH),
    
    # Ma'lumotlar
    "districts": DISTRICTS,
    "hospitals": HOSPITALS,
    "genders": GENDERS,
    "test_types": TEST_TYPES,
    "risk_levels": RISK_LEVELS,
    "trimester1_markers": TRIMESTER1_MARKERS,
    "trimester2_markers": TRIMESTER2_MARKERS,
    "risk_thresholds": RISK_THRESHOLDS,
    
    # Tizim
    "system_mode": SYSTEM_MODE,
    "system_api_version": SYSTEM_API_VERSION,
    "system_timezone": SYSTEM_TIMEZONE,
    "system_encoding": SYSTEM_ENCODING,
    
    # Ilovalar
    "date_formats": DATE_FORMATS,
    "months_uz": MONTHS_UZ,
    "weekdays_uz": WEEKDAYS_UZ,
    "messages": MESSAGES,
    "color_scheme": COLOR_SCHEME,
    
    # Rollar va ruxsatlar
    "user_roles": USER_ROLES,
    "role_permissions": ROLE_PERMISSIONS,
    "authorized_computers": AUTHORIZED_COMPUTERS,
    "ip_selection_options": IP_SELECTION_OPTIONS,
    "local_debug_mode": LOCAL_DEBUG_MODE,
    
    # Qo'shimcha modullar konfiguratsiyasi
    "chat_config": CHAT_CONFIG,
    "default_tags": DEFAULT_TAGS,
    "ai_risk_config": AI_RISK_CONFIG,
    "export_config": EXPORT_CONFIG,
}

# ============================================================================
# CSS STILLARI (avvalgidek qoladi, uzunligi uchun qisqartirildi)
# ============================================================================

STREAMLIT_CSS = """
<style>
/* Asosiy stillar */
.stApp {
    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* Tugmalar */
.stButton > button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 10px;
    border: none;
    padding: 12px 28px;
    font-weight: 600;
    font-size: 16px;
    cursor: pointer;
    transition: all 0.3s ease;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.2);
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3);
}

/* Risk tugmalari */
.risk-high-button {
    background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%) !important;
}
.risk-medium-button {
    background: linear-gradient(135deg, #ff9800 0%, #f57c00 100%) !important;
}
.risk-low-button {
    background: linear-gradient(135deg, #4CAF50 0%, #388E3C 100%) !important;
}

/* Method badge'lari */
.method-fmf {
    background: #667eea;
    color: white;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 11px;
}
.method-prisca {
    background: #4CAF50;
    color: white;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 11px;
}
.method-lifecycle {
    background: #ff9800;
    color: white;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 11px;
}
.method-astraia {
    background: #9c27b0;
    color: white;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 11px;
}
.method-ai {
    background: #f44336;
    color: white;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 11px;
}

/* Eksport tugmalari */
.export-button {
    background: linear-gradient(135deg, #4CAF50 0%, #388E3C 100%);
}
.print-button {
    background: linear-gradient(135deg, #ff9800 0%, #f57c00 100%);
}
</style>
"""

# ============================================================================
# UTILITA FUNKSIYALARI
# ============================================================================

def get_config_summary() -> Dict[str, Any]:
    """Konfiguratsiya hisobotini olish"""
    
    viewer_ips = []
    for comp_id, comp_info in AUTHORIZED_COMPUTERS.items():
        if comp_info["role"] in ["viewer", "gynecologist", "geneticist"]:
            viewer_ips.append(comp_info["ip_address"])
    
    return {
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "mode": SYSTEM_MODE,
        "database_path": str(DB_PATH),
        "chat_db_path": str(CHAT_DB_PATH),
        "tags_db_path": str(TAGS_DB_PATH),
        "directories": {
            "data": str(DATA_DIR),
            "reports": str(REPORTS_DIR),
            "exports": str(EXPORTS_DIR),
            "backups": str(BACKUPS_DIR),
            "logs": str(LOGS_DIR),
            "documents": str(DOCUMENTS_DIR),
            "chat": str(CHAT_DATA_DIR),
            "tags": str(TAGS_DATA_DIR),
            "patients": str(PATIENT_DATA_DIR),
        },
        "settings": {
            "default_language": DEFAULT_LANGUAGE,
            "items_per_page": ITEMS_PER_PAGE,
            "auto_refresh": AUTO_REFRESH_INTERVAL,
            "enable_backup": ENABLE_BACKUP,
            "ai_risk_enabled": AI_RISK_CONFIG["enabled"],
            "export_formats": EXPORT_FORMATS,
        },
        "roles": {
            "admin_computer": AUTHORIZED_COMPUTERS["admin-pc"]["ip_address"],
            "geneticist_computers": [AUTHORIZED_COMPUTERS["geneticist-pc"]["ip_address"]],
            "gynecologist_computers": [
                AUTHORIZED_COMPUTERS["gynecologist-pc-1"]["ip_address"],
                AUTHORIZED_COMPUTERS["gynecologist-pc-2"]["ip_address"]
            ],
            "viewer_computers": [AUTHORIZED_COMPUTERS["viewer-pc"]["ip_address"]],
            "ip_selection_options": list(IP_SELECTION_OPTIONS.keys())
        },
        "modules": {
            "chat": True,
            "audio_chat": True,
            "network_chat": True,
            "tags": True,
            "export_import": True,
            "daily_report": True,
            "widgets": True,
            "quick_entry": True,
            "advanced_search": True,
            "notifications": True,
            "risk_assessment": True,
            "statistics": True,
            "reports": True,
            "patient_card": True,
        },
        "risk_methods": AI_RISK_CONFIG["available_methods"],
    }

def validate_config() -> bool:
    """Konfiguratsiyani tekshirish"""
    try:
        # Papkalar mavjudligini tekshirish
        required_dirs = [
            DATA_DIR, REPORTS_DIR, EXPORTS_DIR, BACKUPS_DIR, LOGS_DIR,
            DOCUMENTS_DIR, CHAT_DATA_DIR, TAGS_DATA_DIR, PATIENT_DATA_DIR
        ]
        for directory in required_dirs:
            if not directory.exists():
                directory.mkdir(parents=True, exist_ok=True)
        
        # Konfiguratsiya parametrlarini tekshirish
        assert ITEMS_PER_PAGE > 0, "items_per_page noldan katta bo'lishi kerak"
        assert MAX_FILE_SIZE_MB > 0, "max_file_size_mb noldan katta bo'lishi kerak"
        assert BACKUP_DAYS > 0, "backup_days noldan katta bo'lishi kerak"
        
        # IP manzillarni tekshirish
        assert AUTHORIZED_COMPUTERS["admin-pc"]["ip_address"] == "10.10.2.179", "Admin IP manzili to'g'ri emas"
        
        # IP_SELECTION_OPTIONS bilan AUTHORIZED_COMPUTERS ni solishtirish
        admin_ip = AUTHORIZED_COMPUTERS["admin-pc"]["ip_address"]
        assert any(opt["ip"] == admin_ip for opt in IP_SELECTION_OPTIONS.values()), "IP_SELECTION_OPTIONS da admin IP mavjud emas"
        
        for comp_id, comp_info in AUTHORIZED_COMPUTERS.items():
            ip = comp_info["ip_address"]
            assert any(opt["ip"] == ip for opt in IP_SELECTION_OPTIONS.values()), f"{comp_id} IP manzili ({ip}) IP_SELECTION_OPTIONS da mavjud emas"
        
        return True
    except Exception as e:
        print(f"❌ Konfiguratsiya tekshirishda xatolik: {e}")
        return False


# ============================================================================
# MODUL TEKSHIRISH
# ============================================================================

if __name__ == "__main__":
    if validate_config():
        print("✅ Konfiguratsiya muvaffaqiyatli tekshirildi")
        summary = get_config_summary()
        print(f"Dastur nomi: {summary['app_name']}")
        print(f"Versiya: {summary['version']}")
        print(f"Rejim: {summary['mode']}")
        print(f"Admin IP: {summary['roles']['admin_computer']}")
        print(f"Genetika shifokori IP: {summary['roles']['geneticist_computers'][0]}")
        print(f"Ginekolog IP: {', '.join(summary['roles']['gynecologist_computers'])}")
        print(f"Ko'ruvchi IP: {', '.join(summary['roles']['viewer_computers'])}")
        print(f"IP tanlash variantlari: {len(summary['roles']['ip_selection_options'])} ta")
        print(f"Xavf hisoblash metodlari: {', '.join(summary['risk_methods'])}")
        print(f"Eksport formatlari: {', '.join(summary['settings']['export_formats'])}")
        print(f"Faol modullar: {len([m for m in summary['modules'].values() if m])} ta")
        print(f"AI xavf hisoblash: {'Faol' if summary['settings']['ai_risk_enabled'] else 'Faol emas'}")
        print(f"\n✅ Barcha konfiguratsiyalar to'g'ri!")
    else:
        print("❌ Konfiguratsiyada xatolik mavjud")
