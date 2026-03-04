"""
main.py - Prenatal Skrining Ma'lumotlar Bazasi
YANGI MODULLAR QO'SHILGAN VERSIYA (ТЎЛИҚ ТУЗАТИЛГАН)
"""

import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import os
import sys
import warnings
import traceback
import io
import socket
import json
import time
import logging
from typing import Dict, List, Tuple, Optional, Any

# SQLAlchemy importlari
from sqlalchemy import func, case, or_, and_, extract

warnings.filterwarnings('ignore')

# ============================================================================
# LOGGER NI SOZLASH
# ============================================================================
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ============================================================================
# BIRINCHI NAVBATDA PAGE_CONFIG NI O'RNATAMIZ
# ============================================================================

st.set_page_config(
    page_title="Prenatal Skrining",
    page_icon="👶",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# PROFILINGNI YOQISH
# ============================================================================

DEBUG_MODE = False

# ============================================================================
# KESH TIZIMI VA RESURSLAR
# ============================================================================

@st.cache_resource
def get_database_manager():
    """DatabaseManager ni resource cache orqali yaratish"""
    try:
        from database.db_manager import DatabaseManager
        return DatabaseManager()
    except ImportError as e:
        logger.error(f"DatabaseManager import xatoligi: {e}")
        return None

@st.cache_data(ttl=300, max_entries=50)
def get_cached_statistics(_db):
    """Statistikani keshlash"""
    if _db is None:
        return {
            'total_patients': 0,
            'today_patients': 0,
            'high_risk_count': 0,
            'trimester1_count': 0,
            'trimester2_count': 0,
            'method_stats': {}
        }
    try:
        return _db.get_statistics()
    except Exception as e:
        logger.error(f"Statistika olishda xatolik: {e}")
        return {
            'total_patients': 0,
            'today_patients': 0,
            'high_risk_count': 0,
            'trimester1_count': 0,
            'trimester2_count': 0,
            'method_stats': {}
        }

@st.cache_data(ttl=3600)
def get_cached_districts(_db):
    """Tumanlar ro'yxatini keshlash"""
    try:
        from database.models import District
        return _db.session.query(District).all()
    except:
        return []

@st.cache_data(ttl=3600)
def get_cached_hospitals(_db):
    """Klinikalar ro'yxatini keshlash"""
    try:
        from database.models import Hospital
        return _db.session.query(Hospital).all()
    except:
        return []

# ============================================================================
# SESSIYA STATENI INITIALIZATSIYALASH
# ============================================================================

def init_session_state():
    """Sessiya stateni initializatsiyalash"""
    
    defaults = {
        'db_manager': None,
        'user_role': None,
        'computer_name': None,
        'client_ip': None,
        'is_authorized': False,
        'manual_ip': None,
        'ip_selected': False,
        'remember_ip': True,
        'manual_role': None,
        'manual_name': None,
        'current_page': 1,
        'page_size': 50,
        'selected_menu': "Bosh sahifa",
        'protocol_current': "001",
        't1_protocol': "001",
        't2_protocol': "001",
        'patient_filters': {},
        'search_query': "",
        'last_refresh': time.time(),
        'cache_initialized': False,
        'success_message': None,
        'error_message': None,
        'warning_message': None,
        'info_message': None,
        'bot_status': None,
        'lazy_loaded': {},
        'ip_selection_done': False,
        'guide_tab_index': 0,
        'selected_reject_category': None,
        'selected_reject_category_name': None,
        'editing_note_id': None,
        'selected_patient_id': None,
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    
    if not st.session_state.cache_initialized:
        try:
            from modules.utils import clear_cache
            clear_cache()
        except ImportError:
            pass
        st.session_state.cache_initialized = True
    
    if DEBUG_MODE:
        try:
            from modules.utils import profiler
            profiler.enabled = True
        except ImportError:
            pass

init_session_state()

# ============================================================================
# IP MANZILNI ANIQLASH VA TEKSHIRISH
# ============================================================================

@st.cache_resource
def get_cached_local_ip():
    """Local IP ni keshlash"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            hostname = socket.gethostname()
            return socket.gethostbyname(hostname)
        except:
            return "127.0.0.1"

def get_local_ip() -> str:
    return get_cached_local_ip()

def get_client_ip() -> str:
    if st.session_state.get('manual_ip') and st.session_state.get('ip_selected'):
        return st.session_state.manual_ip
    
    try:
        from streamlit.web.server.websocket_headers import _get_headers
        headers = _get_headers()
        
        if headers:
            if 'X-Forwarded-For' in headers:
                ip = headers['X-Forwarded-For'].split(',')[0].strip()
                if ip and ip != 'unknown' and not ip.startswith('127.'):
                    return ip
            if 'Remote-Addr' in headers:
                ip = headers['Remote-Addr']
                if ip and ip != 'unknown' and not ip.startswith('127.'):
                    return ip
            if 'X-Real-IP' in headers:
                ip = headers['X-Real-IP']
                if ip and ip != 'unknown' and not ip.startswith('127.'):
                    return ip
    except Exception:
        pass
    
    local_ip = get_local_ip()
    if local_ip and not local_ip.startswith('127.'):
        return local_ip
    
    return "10.10.2.179"

def get_user_role_from_ip(ip_address: str) -> tuple:
    try:
        from config import AUTHORIZED_COMPUTERS, LOCAL_DEBUG_MODE
    except ImportError:
        return "admin", "Local mode (config yo'q)"
    
    if LOCAL_DEBUG_MODE:
        return "admin", "Lokal kompyuter (admin rejimi)"
    
    for comp_id, comp_info in AUTHORIZED_COMPUTERS.items():
        if comp_info["ip_address"] == ip_address:
            return comp_info["role"], comp_info["name"]
    
    return None, None

def check_ip_authorization():
    try:
        from config import UNAUTHORIZED_ACCESS_MESSAGE, LOCAL_DEBUG_MODE, AUTHORIZED_COMPUTERS
    except ImportError:
        st.session_state.user_role = "admin"
        st.session_state.computer_name = "Local mode"
        st.session_state.is_authorized = True
        st.session_state.client_ip = "127.0.0.1"
        return True
    
    from datetime import datetime
    
    if LOCAL_DEBUG_MODE:
        st.session_state.user_role = "admin"
        st.session_state.computer_name = "Lokal kompyuter"
        st.session_state.is_authorized = True
        st.session_state.client_ip = "127.0.0.1"
        return True
    
    if st.session_state.get('ip_selected', False) and st.session_state.get('manual_ip'):
        client_ip = st.session_state.manual_ip
        st.session_state.client_ip = client_ip
        st.session_state.user_role = st.session_state.get('manual_role', 'viewer')
        st.session_state.computer_name = st.session_state.get('manual_name', 'Nomalum kompyuter')
        st.session_state.is_authorized = True
        return True
    
    client_ip = get_client_ip()
    st.session_state.client_ip = client_ip
    
    role, computer_name = get_user_role_from_ip(client_ip)
    
    if role is not None:
        st.session_state.user_role = role
        st.session_state.computer_name = computer_name
        st.session_state.is_authorized = True
        return True
    else:
        st.session_state.user_role = None
        st.session_state.computer_name = None
        st.session_state.is_authorized = False
        return False

# ============================================================================
# IP MANZILNI TANLASH INTERFEYSI
# ============================================================================

def show_ip_selection():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .ip-container {
        background: white;
        padding: 40px;
        border-radius: 20px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        text-align: center;
        margin-top: 50px;
    }
    .ip-title {
        color: #333;
        font-size: 28px;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .ip-subtitle {
        color: #666;
        font-size: 16px;
        margin-bottom: 20px;
    }
    .auto-ip {
        background: #e3f2fd;
        color: #1565c0;
        padding: 10px;
        border-radius: 10px;
        margin: 20px 0;
        font-size: 14px;
    }
    .note {
        background: #fff3e0;
        color: #e65100;
        padding: 10px;
        border-radius: 10px;
        margin-top: 20px;
        font-size: 13px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="ip-container">', unsafe_allow_html=True)
        
        st.markdown('<p class="ip-title">🔧 KIM SIZ?</p>', unsafe_allow_html=True)
        st.markdown('<p class="ip-subtitle">Iltimos, rolingizni tanlang</p>', unsafe_allow_html=True)
        
        try:
            from config import IP_SELECTION_OPTIONS
        except ImportError:
            IP_SELECTION_OPTIONS = {
                "Admin (standart)": {"ip": "10.10.2.179", "role": "admin", "name": "Admin kompyuteri"}
            }
        
        auto_ip = get_local_ip()
        if auto_ip and auto_ip != "127.0.0.1":
            st.markdown(f"""
            <div class="auto-ip">
            📡 Avtomat aniqlangan IP: <b>{auto_ip}</b>
            </div>
            """, unsafe_allow_html=True)
        
        selected = st.selectbox(
            "Kim siz?",
            options=list(IP_SELECTION_OPTIONS.keys()),
            label_visibility="collapsed",
            key="ip_selection_select"
        )
        
        for key, value in IP_SELECTION_OPTIONS.items():
            if value["ip"] == auto_ip:
                st.info(f"👆 Avtomat tavsiya: {key}")
                break
        
        remember = st.checkbox("Meni eslab qol", value=True, 
                              help="Keyingi kirishda avtomatik kirish",
                              key="ip_remember_check")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("✅ TASDIQLASH", type="primary", use_container_width=True, key="ip_confirm_button"):
                st.session_state.manual_ip = IP_SELECTION_OPTIONS[selected]["ip"]
                st.session_state.manual_role = IP_SELECTION_OPTIONS[selected]["role"]
                st.session_state.manual_name = IP_SELECTION_OPTIONS[selected]["name"]
                st.session_state.ip_selected = True
                st.session_state.remember_ip = remember
                st.session_state.ip_selection_done = True
                st.rerun()
        
        st.markdown("""
        <div class="note">
        ℹ️ Bu tanlov faqat shu kompyuter uchun. Har bir kompyuter o'z rolini alohida tanlaydi.
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

# ============================================================================
# RUXSATLARNI TEKSHIRISH
# ============================================================================

@st.cache_data(ttl=60)
def get_role_permissions(role):
    try:
        from config import ROLE_PERMISSIONS
        return ROLE_PERMISSIONS.get(role, ROLE_PERMISSIONS["viewer"])
    except ImportError:
        # Standart ruxsatlar
        return {
            "can_view": True, "can_add": True, "can_edit": True, "can_delete": True,
            "can_export": True, "can_import": True, "can_manage_users": True,
            "can_manage_settings": True, "can_view_all_pages": True,
            "can_manage_backup": True, "can_manage_districts": True,
            "can_manage_hospitals": True, "can_manage_tags": True,
            "can_delete_comments": True, "can_send_audio": True,
            "can_create_rooms": True, "can_calculate_risk": True,
            "can_validate_results": True, "can_print_reports": True,
            "can_export_all_formats": True
        }

def check_permission(permission: str) -> bool:
    try:
        from config import LOCAL_DEBUG_MODE
    except ImportError:
        LOCAL_DEBUG_MODE = True
    
    if LOCAL_DEBUG_MODE:
        return True
    
    if 'user_role' not in st.session_state:
        return False
    
    role = st.session_state.user_role
    permissions = get_role_permissions(role)
    
    return permissions.get(permission, False)

def require_permission(permission: str, show_message: bool = True) -> bool:
    if check_permission(permission):
        return True
    
    if show_message:
        try:
            from config import MESSAGES
            msg = MESSAGES.get('permission_denied', 'Ruxsat yoq!')
        except:
            msg = "Ruxsat yo'q!"
        st.error(f"🚫 {msg}")
        role_name = st.session_state.get('user_role', 'Nomalum')
        st.info(f"Sizning rolingiz: **{role_name}**")
    
    return False

def show_role_badge() -> str:
    role = st.session_state.get('user_role', 'viewer')
    computer_name = st.session_state.get('computer_name', 'Nomalum')
    client_ip = st.session_state.get('client_ip', 'Nomalum')
    
    if role == "admin":
        return f"""
        <div style='background: linear-gradient(135deg, #f5b04120, #f39c1220); 
                    padding: 15px; border-radius: 10px; border-left: 5px solid #f39c12; 
                    margin-bottom: 20px;'>
            <span style='background: linear-gradient(135deg, #f5b041 0%, #f39c12 100%);
                        color: white; padding: 5px 15px; border-radius: 20px;
                        font-size: 14px; font-weight: bold; display: inline-block;'>
                👑 ADMINISTRATOR
            </span>
            <p style='margin: 10px 0 0 0;'><strong>Kompyuter:</strong> {computer_name}</p>
            <p style='margin: 5px 0 0 0;'><strong>IP manzil:</strong> {client_ip}</p>
            <p style='margin: 5px 0 0 0; color: #27ae60;'>✅ To'liq huquqlar</p>
        </div>
        """
    elif role == "geneticist":
        return f"""
        <div style='background: linear-gradient(135deg, #9c27b020, #7b1fa220); 
                    padding: 15px; border-radius: 10px; border-left: 5px solid #9c27b0; 
                    margin-bottom: 20px;'>
            <span style='background: linear-gradient(135deg, #9c27b0 0%, #7b1fa2 100%);
                        color: white; padding: 5px 15px; border-radius: 20px;
                        font-size: 14px; font-weight: bold; display: inline-block;'>
                🧬 GENETIK
            </span>
            <p style='margin: 10px 0 0 0;'><strong>Kompyuter:</strong> {computer_name}</p>
            <p style='margin: 5px 0 0 0;'><strong>IP manzil:</strong> {client_ip}</p>
            <p style='margin: 5px 0 0 0; color: #9c27b0;'>✅ Xavf hisoblash huquqi</p>
        </div>
        """
    elif role == "gynecologist":
        return f"""
        <div style='background: linear-gradient(135deg, #5dade220, #3498db20); 
                    padding: 15px; border-radius: 10px; border-left: 5px solid #3498db; 
                    margin-bottom: 20px;'>
            <span style='background: linear-gradient(135deg, #5dade2 0%, #3498db 100%);
                        color: white; padding: 5px 15px; border-radius: 20px;
                        font-size: 14px; font-weight: bold; display: inline-block;'>
                👩‍⚕️ GINEKOLOG
            </span>
            <p style='margin: 10px 0 0 0;'><strong>Kompyuter:</strong> {computer_name}</p>
            <p style='margin: 5px 0 0 0;'><strong>IP manzil:</strong> {client_ip}</p>
            <p style='margin: 5px 0 0 0; color: #3498db;'>✅ Bemor qo'shish huquqi</p>
        </div>
        """
    else:
        return f"""
        <div style='background: linear-gradient(135deg, #95a5a620, #7f8c8d20); 
                    padding: 15px; border-radius: 10px; border-left: 5px solid #7f8c8d; 
                    margin-bottom: 20px;'>
            <span style='background: linear-gradient(135deg, #95a5a6 0%, #7f8c8d 100%);
                        color: white; padding: 5px 15px; border-radius: 20px;
                        font-size: 14px; font-weight: bold; display: inline-block;'>
                👁️ KO'RUVCHI
            </span>
            <p style='margin: 10px 0 0 0;'><strong>Kompyuter:</strong> {computer_name}</p>
            <p style='margin: 5px 0 0 0;'><strong>IP manzil:</strong> {client_ip}</p>
            <p style='margin: 5px 0 0 0; color: #e67e22;'>⚠️ Faqat ko'rish rejimi</p>
        </div>
        """

def get_user_info() -> Dict[str, Any]:
    return {
        'role': st.session_state.get('user_role', 'viewer'),
        'computer_name': st.session_state.get('computer_name', 'Nomalum'),
        'ip_address': st.session_state.get('client_ip', 'Nomalum'),
        'is_authorized': st.session_state.get('is_authorized', False),
        'can_view': check_permission('can_view'),
        'can_add': check_permission('can_add'),
        'can_edit': check_permission('can_edit'),
        'can_delete': check_permission('can_delete'),
        'can_export': check_permission('can_export'),
        'can_manage_settings': check_permission('can_manage_settings'),
        'can_calculate_risk': check_permission('can_calculate_risk'),
        'can_validate_results': check_permission('can_validate_results')
    }

# ============================================================================
# IMPORLAR (try-except билан)
# ============================================================================

# Конфигурацияни импорт қилиш
try:
    from config import (
        STREAMLIT_CSS, APP_CONFIG, DISTRICTS, HOSPITALS, GENDERS,
        TEST_TYPES, MONTHS_UZ, RISK_LEVELS, COLOR_SCHEME,
        TRIMESTER1_MARKERS, TRIMESTER2_MARKERS,
        MESSAGES, DATE_FORMAT, DATETIME_FORMAT,
        USER_ROLES, ROLE_PERMISSIONS, AUTHORIZED_COMPUTERS, LOCAL_DEBUG_MODE,
        CHAT_CONFIG, DEFAULT_TAGS, AI_RISK_CONFIG
    )
    CONFIG_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Config import xatoligi: {e}")
    CONFIG_AVAILABLE = False
    # Standart qiymatlar
    STREAMLIT_CSS = ""
    APP_CONFIG = {"name": "Prenatal Skrining", "version": "3.0.0"}
    DISTRICTS = []
    HOSPITALS = []
    GENDERS = ["Ayol", "Erkak"]
    TEST_TYPES = []
    MONTHS_UZ = {}
    RISK_LEVELS = {}
    COLOR_SCHEME = {}
    TRIMESTER1_MARKERS = {}
    TRIMESTER2_MARKERS = {}
    MESSAGES = {}
    DATE_FORMAT = "%d.%m.%Y"
    DATETIME_FORMAT = "%d.%m.%Y %H:%M"
    USER_ROLES = {}
    ROLE_PERMISSIONS = {}
    AUTHORIZED_COMPUTERS = {}
    LOCAL_DEBUG_MODE = True
    CHAT_CONFIG = {}
    DEFAULT_TAGS = []
    AI_RISK_CONFIG = {}

# Database импорти
try:
    from database.db_manager import DatabaseManager
    from database.models import Patient, District, Hospital, MedicalStaff, Trimester1, Trimester2, Examination
    DB_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Database import xatoligi: {e}")
    DB_AVAILABLE = False

# Utils импорти
try:
    from modules.utils import (
        format_date, format_number, parse_number, 
        calculate_percentage, get_status_icon, get_status_color,
        days_between, parse_date, is_abnormal_test, safe_int, safe_float,
        truncate_text, validate_phone, format_phone, get_age_in_months,
        calculate_gestational_age, calculate_expected_delivery_date,
        calculate_bmi, get_bmi_category, calculate_risk_level, format_risk_ratio,
        check_permission as utils_check_permission, 
        require_permission as utils_require_permission,
        show_role_badge as utils_show_role_badge, 
        get_user_info as utils_get_user_info,
        clear_cache, setup_logging, cache_data, cache_resource,
        PerformanceMonitor, profiler, profile_function, profile_block,
        show_profiling_dashboard
    )
    UTILS_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Utils import xatoligi: {e}")
    UTILS_AVAILABLE = False

# Модулларни импорт қилиш (ҳар бири try-except билан)
try:
    from modules.pregnancies import (
        show_pregnancies_module, 
        add_new_pregnancy_protocol,
        show_pregnancies_list, 
        edit_delete_pregnancy
    )
    PREGNANCIES_AVAILABLE = True
except ImportError:
    PREGNANCIES_AVAILABLE = False
    def show_pregnancies_module(*args, **kwargs):
        st.warning("⚠️ Homiladorlar moduli mavjud emas")
    def add_new_pregnancy_protocol(*args, **kwargs):
        st.warning("⚠️ Homilador qo'shish moduli mavjud emas")
    def show_pregnancies_list(*args, **kwargs):
        st.warning("⚠️ Homiladorlar ro'yxati moduli mavjud emas")
    def edit_delete_pregnancy(*args, **kwargs):
        st.warning("⚠️ Tahrirlash moduli mavjud emas")

try:
    from modules.statistics import show_statistics_module, show_general_statistics
    STATISTICS_AVAILABLE = True
except ImportError:
    STATISTICS_AVAILABLE = False
    def show_statistics_module(*args, **kwargs):
        st.warning("⚠️ Statistika moduli mavjud emas")
    def show_general_statistics(*args, **kwargs):
        st.warning("⚠️ Umumiy statistika moduli mavjud emas")

try:
    from modules.reports import show_reports_module
    REPORTS_AVAILABLE = True
except ImportError:
    REPORTS_AVAILABLE = False
    def show_reports_module(*args, **kwargs):
        st.warning("⚠️ Hisobotlar moduli mavjud emas")

try:
    from modules.risk_assessment import show_risk_assessment_module, calculate_risk_from_patient
    RISK_AVAILABLE = True
except ImportError:
    RISK_AVAILABLE = False
    def show_risk_assessment_module(*args, **kwargs):
        st.warning("⚠️ Xavf hisoblash moduli mavjud emas")
    def calculate_risk_from_patient(*args, **kwargs):
        st.warning("⚠️ Xavf hisoblash moduli mavjud emas")

try:
    from modules.settings import show_settings_module
    SETTINGS_AVAILABLE = True
except ImportError:
    SETTINGS_AVAILABLE = False
    def show_settings_module(*args, **kwargs):
        st.warning("⚠️ Sozlamalar moduli mavjud emas")

try:
    from modules.trimester1 import show_trimester1_module
    TRIMESTER1_AVAILABLE = True
except ImportError:
    TRIMESTER1_AVAILABLE = False
    def show_trimester1_module(*args, **kwargs):
        st.warning("⚠️ 1-trimestr moduli mavjud emas")

try:
    from modules.trimester2 import show_trimester2_module
    TRIMESTER2_AVAILABLE = True
except ImportError:
    TRIMESTER2_AVAILABLE = False
    def show_trimester2_module(*args, **kwargs):
        st.warning("⚠️ 2-trimestr moduli mavjud emas")

try:
    from modules.notifications import show_notifications_panel
    NOTIFICATIONS_AVAILABLE = True
except ImportError:
    NOTIFICATIONS_AVAILABLE = False
    def show_notifications_panel(*args, **kwargs):
        st.warning("⚠️ Ogohlantirishlar moduli mavjud emas")

try:
    from modules.export_import import show_export_import_module
    EXPORT_AVAILABLE = True
except ImportError:
    EXPORT_AVAILABLE = False
    def show_export_import_module(*args, **kwargs):
        st.warning("⚠️ Eksport/Import moduli mavjud emas")

try:
    from modules.daily_report import show_daily_report_module
    DAILY_REPORT_AVAILABLE = True
except ImportError:
    DAILY_REPORT_AVAILABLE = False
    def show_daily_report_module(*args, **kwargs):
        st.warning("⚠️ Kunlik hisobot moduli mavjud emas")

try:
    from modules.tags import show_tags_module
    TAGS_AVAILABLE = True
except ImportError:
    TAGS_AVAILABLE = False
    def show_tags_module(*args, **kwargs):
        st.warning("⚠️ Teglar moduli mavjud emas")

try:
    from modules.widgets import show_stats_widgets
    WIDGETS_AVAILABLE = True
except ImportError:
    WIDGETS_AVAILABLE = False
    def show_stats_widgets(*args, **kwargs):
        st.warning("⚠️ Vidjetlar moduli mavjud emas")

try:
    from modules.quick_entry import show_quick_entry
    QUICK_ENTRY_AVAILABLE = True
except ImportError:
    QUICK_ENTRY_AVAILABLE = False
    def show_quick_entry(*args, **kwargs):
        st.warning("⚠️ Tez kiritish moduli mavjud emas")

try:
    from modules.advanced_search import show_advanced_search
    ADVANCED_SEARCH_AVAILABLE = True
except ImportError:
    ADVANCED_SEARCH_AVAILABLE = False
    def show_advanced_search(*args, **kwargs):
        st.warning("⚠️ Ilg'or qidirish moduli mavjud emas")

# ===== YANGI MODULLAR =====
try:
    from modules.patient_card import show_patient_card
    PATIENT_CARD_AVAILABLE = True
except ImportError:
    PATIENT_CARD_AVAILABLE = False
    def show_patient_card(*args, **kwargs):
        st.warning("⚠️ Bemor kartasi moduli mavjud emas")

try:
    from modules.rejected_samples import show_rejected_samples_module
    REJECTED_SAMPLES_AVAILABLE = True
except ImportError:
    REJECTED_SAMPLES_AVAILABLE = False
    def show_rejected_samples_module(*args, **kwargs):
        st.warning("⚠️ Yaroqsiz namunalar moduli mavjud emas")

try:
    from modules.calculator import show_calculator_module
    CALCULATOR_AVAILABLE = True
except ImportError:
    CALCULATOR_AVAILABLE = False
    def show_calculator_module(*args, **kwargs):
        st.warning("⚠️ Kalkulyator moduli mavjud emas")

try:
    from modules.notes import show_notes_module
    NOTES_AVAILABLE = True
except ImportError:
    NOTES_AVAILABLE = False
    def show_notes_module(*args, **kwargs):
        st.warning("⚠️ Eslatmalar moduli mavjud emas")

try:
    from modules.doctor_guide import show_doctor_guide
    DOCTOR_GUIDE_AVAILABLE = True
except ImportError:
    DOCTOR_GUIDE_AVAILABLE = False
    def show_doctor_guide(*args, **kwargs):
        st.warning("⚠️ Shifokorlar uchun qo'llanma mavjud emas")

try:
    from modules.network_chat import show_network_chat
    NETWORK_CHAT_AVAILABLE = True
except ImportError:
    NETWORK_CHAT_AVAILABLE = False
    def show_network_chat(*args, **kwargs):
        st.warning("⚠️ Tarmoq chat moduli mavjud emas")

try:
    from modules.telegram_bot import get_bot_status, TELEBOT_AVAILABLE, get_cached_bot_stats
    TELEBOT_AVAILABLE = True
except ImportError:
    TELEBOT_AVAILABLE = False
    def get_bot_status():
        return {"bot_running": False, "has_token": False, "messages_sent": 0}
    def get_cached_bot_stats():
        return {"bot_running": False, "has_token": False, "messages_sent": 0}

# ============================================================================
# YORDAMCHI FUNKSIYALAR
# ============================================================================

def check_database_connection():
    try:
        if st.session_state.db_manager is None:
            st.session_state.db_manager = get_database_manager()
        return st.session_state.db_manager
    except Exception as e:
        st.error(f"❌ Bazaga ulanishda xatolik: {str(e)}")
        logger.error(f"Bazaga ulanishda xatolik: {e}")
        return None

def get_sidebar_statistics(db):
    stats = get_cached_statistics(db)
    if stats:
        return {
            'total_patients': stats.get('total_patients', 0),
            'today_patients': stats.get('today_patients', 0),
            'high_risk': stats.get('high_risk_count', 0)
        }
    return {'total_patients': 0, 'today_patients': 0, 'high_risk': 0}

# ============================================================================
# BOSH SAHIFA
# ============================================================================

def show_home_page(db):
    st.header("🏠 Bosh sahifa")
    
    # Role badge ни кўрсатиш
    if UTILS_AVAILABLE:
        st.markdown(utils_show_role_badge(), unsafe_allow_html=True)
    else:
        st.markdown(show_role_badge(), unsafe_allow_html=True)
    
    stats = get_cached_statistics(db)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("👥 Jami homiladorlar", stats.get('total_patients', 0))
    with col2:
        st.metric("⚠️ Yuqori xavf", stats.get('high_risk_count', 0))
    with col3:
        st.metric("📅 Bugungi", stats.get('today_patients', 0))
    with col4:
        st.metric("📊 1-trimestr", stats.get('trimester1_count', 0))
    with col5:
        st.metric("📊 2-trimestr", stats.get('trimester2_count', 0))
    
    if stats.get('method_stats'):
        st.markdown("### 📊 Xavf hisoblash metodlari")
        method_stats = stats['method_stats']
        method_cols = st.columns(len(method_stats))
        for i, (method, count) in enumerate(method_stats.items()):
            with method_cols[i]:
                color = {
                    "FMF": "#667eea",
                    "PRISCA": "#4CAF50",
                    "LifeCycle": "#ff9800",
                    "Astraia": "#9c27b0",
                    "AI_2023": "#f44336"
                }.get(method, "#667eea")
                st.markdown(f"""
                <div style='background: {color}20; padding: 10px; border-radius: 10px; border-left: 3px solid {color};'>
                    <div style='font-size: 12px; color: {color};'>{method}</div>
                    <div style='font-size: 20px; font-weight: bold;'>{count}</div>
                </div>
                """, unsafe_allow_html=True)

# ============================================================================
# SAYDBAR - YANGI MENYU
# ============================================================================

def render_sidebar():
    with st.sidebar:
        col_logo1, col_logo2, col_logo3 = st.columns([1, 2, 1])
        with col_logo2:
            st.image("https://img.icons8.com/color/96/000000/pregnant.png", width=80)
        
        role = st.session_state.get('user_role', 'viewer')
        computer_name = st.session_state.get('computer_name', 'Nomalum')
        client_ip = st.session_state.get('client_ip', 'Nomalum')
        
        role_display = {
            "admin": "ADMINISTRATOR",
            "geneticist": "GENETIK",
            "gynecologist": "GINEKOLOG",
            "viewer": "KO'RUVCHI"
        }.get(role, "KO'RUVCHI")
        
        role_color = {
            "admin": "#f39c12",
            "geneticist": "#9c27b0",
            "gynecologist": "#3498db",
            "viewer": "#95a5a6"
        }.get(role, "#95a5a6")
        
        role_icon = {
            "admin": "👑",
            "geneticist": "🧬",
            "gynecologist": "👩‍⚕️",
            "viewer": "👁️"
        }.get(role, "👁️")
        
        st.markdown(f"""
        <div style='text-align: center; background: rgba(255,255,255,0.1); padding: 10px; border-radius: 10px; margin-bottom: 10px;'>
            <span style='background: {role_color}; color: white; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: bold;'>
                {role_icon} {role_display}
            </span>
            <p style='margin: 5px 0 0 0; color: white; font-size: 11px;'>{computer_name}</p>
            <p style='margin: 0; color: #ecf0f1; font-size: 10px;'>IP: {client_ip}</p>
        </div>
        """, unsafe_allow_html=True)
        
        app_name = APP_CONFIG.get('name', "Prenatal Skrining")
        app_version = APP_CONFIG.get('version', "3.0.0")
        
        st.markdown(f"""
        <div style='text-align: center; margin-bottom: 10px;'>
            <h4 style='color: #667eea; margin: 0; font-size: 16px;'>{app_name}</h4>
            <p style='color: #764ba2; margin: 0; font-size: 11px;'>v{app_version}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # YANGI MENYU - 13+ MODUL
        menu_icons = {
            "Bosh sahifa": "house",
            "👥 Homiladorlar": "people",
            "📋 Bemor kartasi": "person-lines-fill",
            "❌ Yaroqsiz namunalar": "exclamation-triangle",
            "1️⃣ 1-trimestr": "1-circle",
            "2️⃣ 2-trimestr": "2-circle",
            "📊 Statistika": "graph-up",
            "📄 Hisobotlar": "file-earmark-text",
            "🤖 Xavf hisoblash": "robot",
            "🧮 Kalkulyator": "calculator",
            "📝 Eslatmalar": "stickies",
            "👨‍⚕️ Shifokorlar uchun": "book",
            "💬 Tarmoq chat": "chat-dots",
            "⚡ Tez kiritish": "lightning",
            "🔍 Ilg'or qidirish": "search",
            "🏷️ Teglar": "tags",
            "📊 Vidjetlar": "bar-chart",
            "🔔 Ogohlantirishlar": "bell",
            "📤 Eksport/Import": "arrow-left-right",
            "📅 Kunlik hisobot": "calendar",
        }
        
        if role in ["admin", "geneticist"] or LOCAL_DEBUG_MODE:
            menu_icons["⚙️ Sozlamalar"] = "gear"
        
        menu_icons["❓ Yordam"] = "question-circle"
        
        menu_options = list(menu_icons.keys())
        menu_icons_list = list(menu_icons.values())
        
        try:
            default_index = 0
            if st.session_state.selected_menu in menu_options:
                default_index = menu_options.index(st.session_state.selected_menu)
            
            selected = option_menu(
                menu_title=None,
                options=menu_options,
                icons=menu_icons_list,
                menu_icon="cast",
                default_index=default_index,
                styles={
                    "container": {"padding": "0!important", "background-color": "transparent"},
                    "icon": {"color": "#667eea", "font-size": "14px"},
                    "nav-link": {
                        "font-size": "13px", "text-align": "left", "margin": "2px 0",
                        "padding": "6px 10px", "border-radius": "6px",
                    },
                    "nav-link-selected": {
                        "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
                    }
                },
                key="main_menu"
            )
            
            if selected != st.session_state.selected_menu:
                st.session_state.selected_menu = selected
                st.rerun()
            
        except Exception as e:
            st.error(f"Menu xatosi: {str(e)}")
        
        if st.session_state.db_manager:
            stats = get_sidebar_statistics(st.session_state.db_manager)
            st.markdown("### 📊 Statistika")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("👥", stats['total_patients'])
            with col2:
                st.metric("⚠️", stats['high_risk'])
        
        if TELEBOT_AVAILABLE:
            try:
                bot_status = get_cached_bot_stats()
                
                st.markdown("---")
                st.markdown("### 🤖 Telegram Bot")
                
                if bot_status.get('bot_running'):
                    st.success("✅ Bot ishlayapti")
                    st.caption(f"📨 {bot_status.get('messages_sent', 0)} ta xabar")
                elif bot_status.get('has_token'):
                    st.warning("⏸ Bot to'xtatilgan")
                else:
                    st.info("⚙️ Bot sozlanmagan")
            except:
                pass
        
        st.markdown("---")
        st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea10, #764ba210); padding: 8px; border-radius: 8px;'>
            <p style='margin: 0; font-size: 10px; color: #666; text-align: center;'>
                © 2024 Tibbiyot Texnologiyalari Markazi
            </p>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# ASOSIY KONTENT - YANGI MODULLАР
# ============================================================================

def render_content(db):
    selected = st.session_state.selected_menu
    
    if st.session_state.success_message:
        st.success(st.session_state.success_message)
        st.session_state.success_message = None
    if st.session_state.error_message:
        st.error(st.session_state.error_message)
        st.session_state.error_message = None
    
    try:
        if selected == "Bosh sahifa":
            show_home_page(db)
        
        elif selected == "👥 Homiladorlar":
            if PREGNANCIES_AVAILABLE:
                show_pregnancies_module(db)
            else:
                st.warning("⚠️ Homiladorlar moduli mavjud emas")
        
        elif selected == "📋 Bemor kartasi":
            show_patient_card(db)
        
        elif selected == "❌ Yaroqsiz namunalar":
            if require_permission("can_view"):
                show_rejected_samples_module(db)
            else:
                st.error("🚫 Bu bo'limga kirish uchun ruxsat talab etiladi!")
        
        elif selected == "1️⃣ 1-trimestr":
            if TRIMESTER1_AVAILABLE:
                show_trimester1_module(db)
            else:
                st.warning("⚠️ 1-trimestr moduli mavjud emas")
        
        elif selected == "2️⃣ 2-trimestr":
            if TRIMESTER2_AVAILABLE:
                show_trimester2_module(db)
            else:
                st.warning("⚠️ 2-trimestr moduli mavjud emas")
        
        elif selected == "📊 Statistika":
            if STATISTICS_AVAILABLE:
                show_statistics_module(db)
            else:
                st.warning("⚠️ Statistika moduli mavjud emas")
        
        elif selected == "📄 Hisobotlar":
            if REPORTS_AVAILABLE:
                show_reports_module(db)
            else:
                st.warning("⚠️ Hisobotlar moduli mavjud emas")
        
        elif selected == "🤖 Xavf hisoblash":
            if RISK_AVAILABLE:
                show_risk_assessment_module(db)
            else:
                st.warning("⚠️ Xavf hisoblash moduli mavjud emas")
        
        elif selected == "🧮 Kalkulyator":
            show_calculator_module()
        
        elif selected == "📝 Eslatmalar":
            show_notes_module()
        
        elif selected == "👨‍⚕️ Shifokorlar uchun":
            show_doctor_guide()
        
        elif selected == "💬 Tarmoq chat":
            show_network_chat()
        
        elif selected == "⚡ Tez kiritish":
            if QUICK_ENTRY_AVAILABLE:
                show_quick_entry(db)
            else:
                st.warning("⚠️ Tez kiritish moduli mavjud emas")
        
        elif selected == "🔍 Ilg'or qidirish":
            if ADVANCED_SEARCH_AVAILABLE:
                show_advanced_search(db)
            else:
                st.warning("⚠️ Ilg'or qidirish moduli mavjud emas")
        
        elif selected == "🏷️ Teglar":
            if TAGS_AVAILABLE:
                show_tags_module(db, st.session_state.get('selected_patient_id'))
            else:
                st.warning("⚠️ Teglar moduli mavjud emas")
        
        elif selected == "📊 Vidjetlar":
            if WIDGETS_AVAILABLE:
                show_stats_widgets(db)
            else:
                st.warning("⚠️ Vidjetlar moduli mavjud emas")
        
        elif selected == "🔔 Ogohlantirishlar":
            if NOTIFICATIONS_AVAILABLE:
                show_notifications_panel(db)
            else:
                st.warning("⚠️ Ogohlantirishlar moduli mavjud emas")
        
        elif selected == "📤 Eksport/Import":
            if EXPORT_AVAILABLE:
                show_export_import_module(db)
            else:
                st.warning("⚠️ Eksport/Import moduli mavjud emas")
        
        elif selected == "📅 Kunlik hisobot":
            if DAILY_REPORT_AVAILABLE:
                show_daily_report_module(db)
            else:
                st.warning("⚠️ Kunlik hisobot moduli mavjud emas")
        
        elif selected == "⚙️ Sozlamalar":
            if st.session_state.user_role == "admin" or LOCAL_DEBUG_MODE:
                if SETTINGS_AVAILABLE:
                    show_settings_module(db)
                else:
                    st.warning("⚠️ Sozlamalar moduli mavjud emas")
            else:
                st.error("🚫 Bu bo'limga kirish uchun admin huquqlari talab etiladi!")
        
        elif selected == "❓ Yordam":
            show_help_page(db)
    
    except Exception as e:
        st.error(f"❌ Xatolik: {str(e)}")
        logger.error(f"Sahifa yuklashda xatolik: {e}", exc_info=True)

def show_help_page(db):
    st.header("❓ Yordam")
    
    if UTILS_AVAILABLE:
        st.markdown(utils_show_role_badge(), unsafe_allow_html=True)
    else:
        st.markdown(show_role_badge(), unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["📘 Qo'llanma", "ℹ️ Dastur haqida", "📊 Tizim ma'lumotlari"])
    
    with tab1:
        st.markdown("""
        ### 📘 Foydalanuvchi qo'llanmasi
        
        **Admin kompyuterida** (10.10.2.179):
        - `run.bat` ni ishga tushiring
        
        **Boshqa kompyuterlarda:**
        - Brauzerda `http://10.10.2.179:8501` ga kiring
        - Rolingizni tanlang
        
        **Modullar (13+):**
        - 👥 Homiladorlar - homilador ayollarni boshqarish
        - 📋 Bemor kartasi - har bir bemor haqida to'liq ma'lumot
        - ❌ Yaroqsiz namunalar - laboratoriya sifatini nazorat qilish
        - 1️⃣ 1-trimestr - 78 analiz / protokol
        - 2️⃣ 2-trimestr - 84 analiz / protokol
        - 🤖 Xavf hisoblash - 5 xil metod
        - 🧮 Kalkulyator - MoM, xavf, BMI, doza hisoblash
        - 📝 Eslatmalar - shaxsiy eslatmalar va rejalar
        - 👨‍⚕️ Shifokorlar uchun - tez qo'llanma va algoritmlar
        - 💬 Chat - xodimlar bilan muloqot
        - 🤖 Telegram Bot - bemorlarga natijalarni yuborish
        """)
    
    with tab2:
        app_name = APP_CONFIG.get('name', "Prenatal Skrining")
        app_version = APP_CONFIG.get('version', "3.0.0")
        app_description = APP_CONFIG.get('description', "Prenatal skrining tizimi")
        app_author = APP_CONFIG.get('author', "Tibbiyot Texnologiyalari Markazi")
        app_year = APP_CONFIG.get('year', "2024")
        
        st.markdown(f"""
        ### {app_name}
        **Versiya:** {app_version}
        **Tavsif:** {app_description}
        **Muallif:** {app_author}
        **Yil:** {app_year}
        """)
    
    with tab3:
        st.markdown("### 📊 Tizim ma'lumotlari")
        try:
            from config import get_config_summary
            summary = get_config_summary()
            
            col1, col2 = st.columns(2)
            with col1:
                # Oddiy string formatlash - f-string ichida qo'shtirnoq muammosi йўқ
                dastur_nomi = summary.get('app_name', 'Noma`lum')
                versiya = summary.get('version', 'Noma`lum')
                rejim = summary.get('mode', 'Noma`lum')
                baza = summary.get('database_path', 'Noma`lum')
                
                st.markdown(f"**Dastur nomi:** {dastur_nomi}")
                st.markdown(f"**Versiya:** {versiya}")
                st.markdown(f"**Rejim:** {rejim}")
                st.markdown(f"**Baza:** {baza}")
            
            with col2:
                admin_ip = summary.get('roles', {}).get('admin_computer', 'Noma`lum')
                genetik_ip = summary.get('roles', {}).get('geneticist_computers', ['Noma`lum'])[0]
                ginekolog_ips = summary.get('roles', {}).get('gynecologist_computers', ['Noma`lum'])
                koruvchi_ips = summary.get('roles', {}).get('viewer_computers', ['Noma`lum'])
                
                st.markdown(f"**Admin IP:** {admin_ip}")
                st.markdown(f"**Genetik IP:** {genetik_ip}")
                st.markdown(f"**Ginekolog IP:** {', '.join(ginekolog_ips)}")
                st.markdown(f"**Ko'ruvchi IP:** {', '.join(koruvchi_ips)}")
            
            st.markdown("---")
            
            risk_methods = summary.get('risk_methods', ['Noma`lum'])
            export_formats = summary.get('settings', {}).get('export_formats', ['Noma`lum'])
            ai_enabled = summary.get('settings', {}).get('ai_risk_enabled', False)
            
            st.markdown(f"**Xavf metodlari:** {', '.join(risk_methods)}")
            st.markdown(f"**Eksport formatlari:** {', '.join(export_formats)}")
            st.markdown(f"**AI xavf hisoblash:** {'✅ Faol' if ai_enabled else '❌ Faol emas'}")
            
        except Exception as e:
            st.info("ℹ️ Tizim ma'lumotlari yuklanmadi")
            logger.error(f"Config summary xatoligi: {e}")

# ============================================================================
# ASOSIY FUNKSIYA
# ============================================================================

def main():
    """Asosiy dastur funksiyasi"""
    
    # IP tanlash sahifasi
    if not st.session_state.get('ip_selected', False):
        show_ip_selection()
        return
    
    # CSS stillarni qo'llash
    if STREAMLIT_CSS:
        st.markdown(STREAMLIT_CSS, unsafe_allow_html=True)
    
    # IP autorizatsiyasini tekshirish
    if not check_ip_authorization():
        from config import UNAUTHORIZED_ACCESS_MESSAGE
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M")
        st.error(UNAUTHORIZED_ACCESS_MESSAGE.format(
            st.session_state.get('client_ip', 'Nomalum'), 
            current_time
        ))
        st.stop()
    
    # Bazaga ulanish
    db = check_database_connection()
    if db is None:
        st.warning("⚠️ Ma'lumotlar bazasiga ulanishda muammo. Cheklangan rejimda ishlanmoqda.")
    
    # Sidebar va kontentni ko'rsatish
    render_sidebar()
    render_content(db)
    
    # Vaqti-vaqti bilan keshlarni tozalash
    if time.time() - st.session_state.last_refresh > 600:  # 10 daqiqa
        st.session_state.last_refresh = time.time()
        try:
            from modules.utils import clear_cache
            clear_cache()
        except ImportError:
            pass

# ============================================================================
# Dastur ishga tushirilganda
# ============================================================================

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"⚠️ Dastur xatosi: {str(e)}")
        logger.error(f"Dastur xatosi: {e}", exc_info=True)
        
        # Qayta ishga tushirish tugmasi
        if st.button("🔄 Qayta ishga tushirish"):
            # Sessiyani tozalash
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
