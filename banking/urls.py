# banking/urls.py
from django.urls import path
from .views import VerifyAccountView, InitiateDebitView, PaymentCallbackView
from .views import AccountListAPI
from django.contrib import admin
from django.urls import path, include

# API endpoints for banking operations
urlpatterns = [
    # Endpoints de l'API Banking
    path('accounts/', AccountListAPI.as_view(), name='account-list'),
    path('accounts/verify/', VerifyAccountView.as_view(), name='verify-account'),
    path('payments/initiate/', InitiateDebitView.as_view(), name='initiate-debit'),
    path('callbacks/payment-status/', PaymentCallbackView.as_view(), name='payment-callback'),
]

