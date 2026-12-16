"""
Django settings for djangopro project.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-=1t39x8!kdu=21d-gt*2csy&fgmg=rdiof)%n)p@grrdro_ytu'
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'djangopro.apps.MongoAdminConfig',
    'djangopro.apps.MongoAuthConfig',
    'djangopro.apps.MongoContentTypesConfig',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_mongodb_backend',
    'djangoapp',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'djangopro.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'djangoapp.context_processors.department_menu',
            ],
        },
    },
]

WSGI_APPLICATION = 'djangopro.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django_mongodb_backend',
        'HOST': 'mongodb://localhost:27017/',
        'NAME': 'studentdb',
    }
}

DATABASE_ROUTERS = ['django_mongodb_backend.routers.MongoRouter']

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django_mongodb_backend.fields.ObjectIdAutoField'

MIGRATION_MODULES = {
    'admin': 'mongo_migrations.admin',
    'auth': 'mongo_migrations.auth',
    'contenttypes': 'mongo_migrations.contenttypes',
}

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

COLLEGE_ADMIN_USERNAME = 'admin'
COLLEGE_ADMIN_PASSWORD = 'admin123'
SUPERADMIN_DEFAULT_SECRET = 'GEC-SUPER-2024'
SUPERADMIN_DEFAULT_USERNAME = 'superadmin'
SUPERADMIN_DEFAULT_PASSWORD = 'super@123'
COLLEGE_EMAIL_DOMAIN = 'geckdr.ac.in'
# Secret key staff must enter before the faculty registration form is shown.
FACULTY_REGISTER_SECRET = os.environ.get('FACULTY_REGISTER_SECRET', 'GEC-FACULTY-2026')
COLLEGE_INFO_EMAIL = 'info@geckdr.ac.in'
COLLEGE_PRINCIPAL_EMAIL = 'principal@geckdr.ac.in'

# Secret key asked before the Admin / Department / Exam Cell login forms (used only until it is regenerated).
PORTAL_LOGIN_DEFAULT_KEY = os.environ.get('PORTAL_LOGIN_DEFAULT_KEY', 'GEC-LOGIN-2026')
