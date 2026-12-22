import os
from pathlib import Path
from django.utils.translation import gettext_lazy as _

# ส่วนนี้คือที่อยู่ฐานของโปรเจกต์
BASE_DIR = Path(__file__).resolve().parent.parent

# ความลับและโหมดการทำงาน — เก็บตามของเดิมนะครับ
SECRET_KEY = 'ใส่ SECRET_KEY ของคุณตรงนี้'
DEBUG = True
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

# แอปที่ติดตั้ง
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # แอปของเรา
    'cards',
    'accounts',
]

# ✅ ส่วนสำคัญ: Middleware เรียงลำดับถูกต้องแล้ว
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',  # ✅ สำคัญ: ต้องอยู่ตรงนี้
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# ฐานข้อมูล — เก็บตามของเดิมนะครับ
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ✅ ส่วนตั้งค่าภาษา — แก้เรียบร้อยแล้ว
LANGUAGE_CODE = 'th'  # เปลี่ยนจาก en-us เป็น th

TIME_ZONE = 'Asia/Bangkok'  # เขตเวลาไทย
USE_I18N = True              # เปิดใช้ระบบแปลภาษา
USE_TZ = True

# รายการภาษาที่รองรับ
LANGUAGES = [
    ('th', _('Thai')),
    ('en', _('English')),
]

# ที่อยู่ของไฟล์แปลภาษา
LOCALE_PATHS = [
    BASE_DIR / 'locale',
]

# ที่อยู่ไฟล์สถิต
STATIC_URL = 'static/'
STATICFILES_DIRS = [
    BASE_DIR / "static",
]
STATIC_ROOT = BASE_DIR / 'staticfiles'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'core:dashboard'
LOGOUT_REDIRECT_URL = 'accounts:login'