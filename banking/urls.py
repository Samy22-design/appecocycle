# banking/urls.py
from django.urls import path
from .views import VerifyAccountView, InitiateDebitView, PaymentCallbackView

# API endpoints for banking operations
urlpatterns = [
    path('accounts/verify/', VerifyAccountView.as_view(), name='verify-account'),        # Verify account
    path('payments/initiate/', InitiateDebitView.as_view(), name='initiate-debit'),      # Initiate debit
    path('callbacks/payment-status/', PaymentCallbackView.as_view(), name='payment-callback'),  # Callback
]