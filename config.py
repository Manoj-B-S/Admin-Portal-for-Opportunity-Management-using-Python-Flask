import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECRET_KEY = os.environ.get("SECRET_KEY", "qf-admin-super-secret-key-2026")
DATABASE = os.path.join(BASE_DIR, "qf_admin.db")
REMEMBER_ME_DAYS = 30
SESSION_DAYS = 1
