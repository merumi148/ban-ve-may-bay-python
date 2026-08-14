"""
core/config.py
==============
Tập trung toàn bộ cấu hình của ứng dụng.
Đọc giá trị từ file .env (dùng python-dotenv) để tránh hardcode
thông tin nhạy cảm trực tiếp trong source code.

Cách dùng ở nơi khác:
    from core.config import DB_CONFIG, APP_CONFIG
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Tự động tìm và load file .env từ thư mục gốc của dự án
_ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(_ROOT_DIR / ".env")

# ── Cấu hình Cơ sở dữ liệu ──────────────────────────────────
DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "user":     os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "FlightManagementSystem"),
    "port":     int(os.getenv("DB_PORT", 3306)),
}

# ── Cấu hình Ứng dụng ────────────────────────────────────────
APP_CONFIG = {
    "app_name":    "Sky Flight Management System",
    "app_version": "1.0.0",
    "theme":       "dark_blue.xml",
    "window_size": (1100, 750),
    "exports_dir": str(_ROOT_DIR / "exports"),
}
