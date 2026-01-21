"""
URL configuration for Bankdj project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin  # Django admin
from django.urls import path, include  # URL routing tools
from django.http import HttpResponse  # HTTP response object
from rest_framework_simplejwt.views import (TokenObtainPairView, TokenRefreshView,)

# Simple homepage view


def home(request):
    return HttpResponse("Welcome to BankDJ ISO 20022 API!")

# URL patterns for the project


urlpatterns = [
    path('', home, name='home'),                   # Root URL
    path('admin/', admin.site.urls),               # Admin interface
    # JWT authentication endpoints
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/', include('banking.urls'))         # Banking API routes
]


# from django.contrib import admin             # Django admin
# from django.urls import path, include        # URL routing tools
# from django.http import HttpResponse         # HTTP response object
# from rest_framework_simplejwt.views import (
#     TokenObtainPairView,
#     TokenRefreshView,
# )
# # Simple homepage view


# def home(request):
#     # Returns a plain text response
#     return HttpResponse("Welcome to BankDJ ISO 20022 API!")

# # URL patterns for the project


# urlpatterns = [
#     path('', home, name='home'),              # Root URL
#     path('admin/', admin.site.urls),          # Admin interface
#     path('api/', include('banking.urls')),    # Banking API routes
#     # JWT auth endpoints
#     path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),  # Get JWT
#     path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),  # Refresh JWT
# ]


# from django.contrib import admin
# from django.urls import path, include
# from django.http import HttpResponse


# def home(request):
#     return HttpResponse("Welcome to BankDJ ISO 20022 API!")


# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('api/', include('banking.urls')),
# ]
