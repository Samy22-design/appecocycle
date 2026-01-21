from pathlib import Path


# BASE_DIR points to the root directory of the Django project
BASE_DIR = Path(__file__).resolve().parent.parent

# Secret key for cryptographic signing
SECRET_KEY = 'django-insecure-_rb50&%yc=c0%6g8v935zis@ecos3%va2pirc4ff8jhk3o&!ky'

# Debug mode ON (development only)
DEBUG = True

# Hosts allowed to serve the project
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Installed applications
INSTALLED_APPS = [
    'django.contrib.admin',          # Admin interface
    'django.contrib.auth',           # Authentication system
    'django.contrib.contenttypes',   # Content types framework
    'django.contrib.sessions',       # Session management
    'django.contrib.messages',       # Messaging framework
    'django.contrib.staticfiles',    # Static files
    'rest_framework',                # Django REST Framework
    'rest_framework_simplejwt',      # JWT authentication
    'banking',                       # Custom banking app
]

# Middleware stack
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Root URL configuration
ROOT_URLCONF = 'Bankdj.urls'

# Template engine
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# WSGI application entry
WSGI_APPLICATION = 'Bankdj.wsgi.application'

# PostgreSQL database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'bankdb',
        'USER': 'bankuser',
        'PASSWORD': 'StrongPassword123!',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# JWT authentication settings
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    
    'DEFAULT_PARSER_CLASSES': (
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser',
    ),
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Language, timezone, static files
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'




# # Import Path class to manage file paths safely
# from pathlib import Path

# # BASE_DIR points to the root directory of the Django project
# BASE_DIR = Path(__file__).resolve().parent.parent

# # Secret key used for cryptographic signing (sessions, passwords, tokens)
# SECRET_KEY = 'django-insecure-_rb50&%yc=c0%6g8v935zis@ecos3%va2pirc4ff8jhk3o&!ky'

# # Debug mode ON (shows detailed errors – only for development)
# DEBUG = True

# # List of allowed host/domain names
# ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# # Applications enabled in this Django project
# INSTALLED_APPS = [
#     'django.contrib.admin',          # Django admin interface
#     'django.contrib.auth',           # Authentication system
#     'django.contrib.contenttypes',   # Content types framework
#     'django.contrib.sessions',       # Session management
#     'django.contrib.messages',       # Messaging framework
#     'django.contrib.staticfiles',    # Static files (CSS, JS)
#     'rest_framework',                # Django REST Framework
#     'rest_framework_simplejwt',      # JWT authentication
#     'banking',                       # Custom banking application
# ]

# # Middleware components (executed on every request/response)
# MIDDLEWARE = [
#     'django.middleware.security.SecurityMiddleware',     # Security features
#     'django.contrib.sessions.middleware.SessionMiddleware',  # Session handling
#     'django.middleware.common.CommonMiddleware',         # Common HTTP features
#     'django.middleware.csrf.CsrfViewMiddleware',         # CSRF protection
#     'django.contrib.auth.middleware.AuthenticationMiddleware',  # User auth
#     'django.contrib.messages.middleware.MessageMiddleware',   # Messages
#     'django.middleware.clickjacking.XFrameOptionsMiddleware',  # Clickjacking protection
# ]

# # Root URL configuration file
# ROOT_URLCONF = 'Bankdj.urls'

# # Template configuration (HTML rendering)
# TEMPLATES = [
#     {
#         'BACKEND': 'django.template.backends.django.DjangoTemplates',  # Django template engine
#         'DIRS': [],                    # Custom template directories
#         'APP_DIRS': True,              # Load templates from apps
#         'OPTIONS': {
#             'context_processors': [
#                 'django.template.context_processors.request',  # Request object
#                 'django.contrib.auth.context_processors.auth',  # Auth context
#                 'django.contrib.messages.context_processors.messages',  # Messages
#             ],
#         },
#     },
# ]

# # WSGI application entry point for deployment
# WSGI_APPLICATION = 'Bankdj.wsgi.application'

# # Database configuration (PostgreSQL)
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql', # PostgreSQL engine
#         'NAME': 'bankdb',                           # Database name
#         'USER': 'bankuser',                         # Database user
#         'PASSWORD': 'StrongPassword123!',           # Database password
#         'HOST': 'localhost',                        # Database host
#         'PORT': '5432',                             # PostgreSQL port
#     }
# }

# # Password validation rules
# AUTH_PASSWORD_VALIDATORS = [
#     {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'}, # Avoid similar passwords
#     {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},           # Minimum length
#     {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},           # Avoid common passwords
#     {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},          # Avoid numeric-only
# ]

# # Language setting
# LANGUAGE_CODE = 'en-us'

# # Time zone
# TIME_ZONE = 'UTC'

# # Enable internationalization
# USE_I18N = True

# # Enable timezone support
# USE_TZ = True

# # URL prefix for static files
# STATIC_URL = 'static/'

# # Default primary key field type
# DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# """
# Django settings for Bankdj project.

# Generated by 'django-admin startproject' using Django 6.0.

# For more information on this file, see
# https://docs.djangoproject.com/en/6.0/topics/settings/

# For the full list of settings and their values, see
# https://docs.djangoproject.com/en/6.0/ref/settings/
# """

# from pathlib import Path

# # Build paths inside the project like this: BASE_DIR / 'subdir'.
# BASE_DIR = Path(__file__).resolve().parent.parent


# # Quick-start development settings - unsuitable for production
# # See https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

# # SECURITY WARNING: keep the secret key used in production secret!
# SECRET_KEY = 'django-insecure-_rb50&%yc=c0%6g8v935zis@ecos3%va2pirc4ff8jhk3o&!ky'

# # SECURITY WARNING: don't run with debug turned on in production!
# DEBUG = True

# ALLOWED_HOSTS = []


# # Application definition

# INSTALLED_APPS = [
#     'django.contrib.admin',
#     'django.contrib.auth',
#     'django.contrib.contenttypes',
#     'django.contrib.sessions',
#     'django.contrib.messages',
#     'django.contrib.staticfiles',
#     'rest_framework',
#     'banking',
# ]

# MIDDLEWARE = [
#     'django.middleware.security.SecurityMiddleware',
#     'django.contrib.sessions.middleware.SessionMiddleware',
#     'django.middleware.common.CommonMiddleware',
#     'django.middleware.csrf.CsrfViewMiddleware',
#     'django.contrib.auth.middleware.AuthenticationMiddleware',
#     'django.contrib.messages.middleware.MessageMiddleware',
#     'django.middleware.clickjacking.XFrameOptionsMiddleware',
# ]

# ROOT_URLCONF = 'Bankdj.urls'

# TEMPLATES = [
#     {
#         'BACKEND': 'django.template.backends.django.DjangoTemplates',
#         'DIRS': [],
#         'APP_DIRS': True,
#         'OPTIONS': {
#             'context_processors': [
#                 'django.template.context_processors.request',
#                 'django.contrib.auth.context_processors.auth',
#                 'django.contrib.messages.context_processors.messages',
#             ],
#         },
#     },
# ]

# WSGI_APPLICATION = 'Bankdj.wsgi.application'


# # Database
# # https://docs.djangoproject.com/en/6.0/ref/settings/#databases

# # DATABASES = {
# #     'default': {
# #         'ENGINE': 'django.db.backends.sqlite3',
# #         'NAME': BASE_DIR / 'db.sqlite3',   
# #     }
# # }
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': 'bankdb',
#         'USER': 'bankuser',
#         'PASSWORD': 'StrongPassword123!',
#         'HOST': 'localhost',
#         'PORT': '5432',
#     }
# }


# # Password validation
# # https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

# AUTH_PASSWORD_VALIDATORS = [
#     {
#         'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
#     },
# ]


# # Internationalization
# # https://docs.djangoproject.com/en/6.0/topics/i18n/

# LANGUAGE_CODE = 'en-us'

# TIME_ZONE = 'UTC'

# USE_I18N = True

# USE_TZ = True


# # Static files (CSS, JavaScript, Images)
# # https://docs.djangoproject.com/en/6.0/howto/static-files/

# STATIC_URL = 'static/'
