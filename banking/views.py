from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from .models import Account, Transaction, LedgerEntry
from django.db import transaction
from decimal import Decimal
import uuid
from datetime import datetime


class AccountListAPI(generics.ListCreateAPIView):
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated] # Sécurité : il faut être connecté

    def get_queryset(self):
        # On récupère l'utilisateur actuellement connecté
        user = self.request.user
        # On filtre les comptes pour ne retourner que les siens
        return Account.objects.filter(account_holder=user)
# -----------------------------
# 1. Verify Account API (ISO 20022) 
# -----------------------------


class VerifyAccountView(APIView):
    permission_classes = [IsAuthenticated]  # JWT required

    def post(self, request):
        # Extract IBAN from request (pain.001 style JSON)
        iban = request.data.get('DbtrAcct', {}).get('Id', {}).get('IBAN')
        if not iban:
            return Response({
                "Error": "2000", "Description": "Missing IBAN", "Result": "FAILED"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            account = Account.objects.get(iban=iban)
            if account.status != 'ACTIVE':
                return Response({
                    "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
                    "Acct": {"IBAN": iban, "Status": account.status},
                    "TxSts": "RJCT",
                    "Reason": f"Account is {account.status}"
                })

            return Response({
                "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
                "Acct": {
                    "IBAN": account.iban,
                    "Nm": account.account_holder,
                    "Ccy": account.currency,
                    "Bal": str(account.balance),   # ✅ FIX
                    # "Bal": float(account.balance),
                    "Status": account.status
                },
                "TxSts": "ACCP"
            })

        except Account.DoesNotExist:
            return Response({
                "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
                "Acct": {"IBAN": iban},
                "TxSts": "RJCT",
                "Reason": "Account not found"
            }, status=status.HTTP_404_NOT_FOUND)


# -----------------------------
# 2. Initiate Debit API with Ledger
# -----------------------------
class InitiateDebitView(APIView):
    permission_classes = [IsAuthenticated]      # JWT authentication required

    def post(self, request):
        debtor_iban = request.data.get('DbtrAcct', {}).get('Id', {}).get('IBAN')
        beneficiary_iban = request.data.get('CdtrAcct', {}).get('Id', {}).get('IBAN')
        instructed_amount = Decimal(
            request.data.get('InstdAmt', {}).get('Value', 0)
        )
        currency = request.data.get('InstdAmt', {}).get('Ccy', 'XAF')
        end_to_end_id = request.data.get('PmtId', {}).get(
            'EndToEndId',
            str(uuid.uuid4())
        )

        if not debtor_iban or not beneficiary_iban or instructed_amount <= 0:
            return Response(
                {"Error": "Invalid request data"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            debtor = Account.objects.get(iban=debtor_iban)
            
            # account must be active
            if debtor.status != 'ACTIVE':
                return Response(
                    {"Error": f"Account is {debtor.status}"},
                    status=status.HTTP_403_FORBIDDEN
                )
                
            if debtor.balance < instructed_amount:
                return Response(
                    {"Error": "Insufficient funds"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            transaction_number = str(uuid.uuid4())[:12]   # Bank internal ref

            # ✅ FIX: Atomic banking transaction
            with transaction.atomic():                 
                # Debit account balance
                debtor.balance -= instructed_amount
                debtor.save()

                # Ledger entry (accounting trace)
                LedgerEntry.objects.create(
                    account=debtor,
                    transaction_number=transaction_number,
                    debit=instructed_amount,
                    credit=0,
                    description=f"Transfer to {beneficiary_iban}"
                )

                # Transaction record
                Transaction.objects.create(
                    end_to_end_id=end_to_end_id,
                    transaction_number=transaction_number,
                    debtor=debtor,
                    beneficiary=beneficiary_iban,
                    instructed_amount=instructed_amount,
                    currency=currency,
                    status='ACCP'
                )

            return Response({
                "TxSts": "ACCP",
                "EndToEndId": end_to_end_id,
                "BankTransactionId": transaction_number
            })

        except Account.DoesNotExist:
            return Response(
                {"Error": "Debtor account not found"},
                status=status.HTTP_404_NOT_FOUND
            )

# class InitiateDebitView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         debtor_iban = request.data.get('DbtrAcct', {}).get('Id', {}).get('IBAN')
#         instructed_amount = Decimal(request.data.get('InstdAmt', {}).get('Value', 0))
#         currency = request.data.get('InstdAmt', {}).get('Ccy', 'XAF')
#         end_to_end_id = request.data.get('PmtId', {}).get('EndToEndId', str(uuid.uuid4()))
#         beneficiary_iban = request.data.get('CdtrAcct', {}).get('Id', {}).get('IBAN')

#         if not debtor_iban or instructed_amount <= 0:
#             return Response({"Error": "2000", "Description": "Invalid IBAN or Amount", "Result": "FAILED"}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             debtor_account = Account.objects.get(iban=debtor_iban)
#             beneficiary = Beneficiary.objects.get(iban=beneficiary_iban) if beneficiary_iban else None

#             if debtor_account.balance < instructed_amount:
#                 return Response({
#                     "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                     "Acct": {"IBAN": debtor_iban, "Bal": float(debtor_account.balance)},
#                     "InstdAmt": float(instructed_amount),
#                     "TxSts": "RJCT",
#                     "Reason": "Insufficient funds"
#                 }, status=status.HTTP_400_BAD_REQUEST)

#             # Debit debtor account
#             debtor_account.balance -= instructed_amount
#             debtor_account.save()

#             # Credit beneficiary account (ledger entry only for now)
#             if beneficiary:
#                 LedgerEntry.objects.create(
#                     account=debtor_account,
#                     debit=instructed_amount,
#                     credit=0,
#                     description=f"Payment to {beneficiary.name} ({beneficiary.iban})"
#                 )

#             # Create transaction record
#             transaction = Transaction.objects.create(
#                 debtor=debtor_account,
#                 beneficiary=beneficiary,
#                 instructed_amount=instructed_amount,
#                 currency=currency,
#                 end_to_end_id=end_to_end_id,
#                 transaction_number=str(uuid.uuid4())[:10],
#                 status='ACCP'  # immediately accepted in ledger
#             )

#             return Response({
#                 "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                 "PmtId": {"EndToEndId": end_to_end_id},
#                 "TxSts": "ACCP",
#                 "bankOperationId": transaction.transaction_number
#             })

#         except Account.DoesNotExist:
#             return Response({"Error": "Account not found"}, status=status.HTTP_404_NOT_FOUND)
#         except Beneficiary.DoesNotExist:
#             return Response({"Error": "Beneficiary not found"}, status=status.HTTP_404_NOT_FOUND)

# -----------------------------
# 3. Payment Callback API
# -----------------------------


class PaymentCallbackView(APIView):
    """
    This API simulates a payment status callback from the bank or ISO 20022 system.
    For example, it updates the transaction status externally.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Get the transaction number and new status from callback
        transaction_number = request.data.get('transaction_number')
        new_status = request.data.get('status')  # ACCP, RJCT, PDNG

        if not transaction_number or new_status not in ['ACCP', 'RJCT', 'PDNG']:
            return Response({"Error": "Invalid callback data"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            transaction = Transaction.objects.get(transaction_number=transaction_number)
            transaction.status = new_status
            transaction.save()

            return Response({
                "transaction_number": transaction.transaction_number,
                "new_status": transaction.status,
                "message": "Transaction status updated successfully"
            })

        except Transaction.DoesNotExist:
            return Response({"Error": "Transaction not found"}, status=status.HTTP_404_NOT_FOUND)
        
        
# from rest_framework.views import APIView        # Base API view class
# from rest_framework.response import Response    # API response object
# from rest_framework import status               # HTTP status codes
# from .models import Account, Transaction, Beneficiary    # Database models
# from .serializers import VerifyAccountSerializer       # Import serializers
# from decimal import Decimal                     # Decimal for money
# import uuid                                     # Unique ID generation
# from datetime import datetime                   # Date & time utilities


# # -------------------------
# # 1. Verify Account API
# # ISO 20022 equivalent: Account Verification before payment
# # -------------------------
# class VerifyAccountView(APIView):

#     # Handle POST request
#     def post(self, request):
#         # Extract IBAN from ISO 20022-style JSON
#         iban = request.data.get('DbtrAcct', {}).get('Id', {}).get('IBAN')

#         # If IBAN is missing, return error
#         if not iban:
#             return Response(
#                 {"Error": "2000", "Description": "Missing IBAN", "Result": "FAILED"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         try:
#             # Retrieve account from database
#             account = Account.objects.get(iban=iban)

#             # If account is not active, reject
#             if account.status != 'ACTIVE':
#                 return Response({
#                     "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                     "Acct": {"IBAN": iban, "Status": account.status},
#                     "TxSts": "RJCT",
#                     "Reason": f"Account is {account.status}"
#                 })

#             # Account is valid and active
#             return Response({
#                 "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                 "Acct": {
#                     "IBAN": account.iban,
#                     "Nm": account.account_holder,
#                     "Ccy": account.currency,
#                     "Bal": float(account.balance),
#                     "Status": account.status
#                 },
#                 "TxSts": "ACCP"
#             })

#         # Account not found
#         except Account.DoesNotExist:
#             return Response({
#                 "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                 "Acct": {"IBAN": iban},
#                 "TxSts": "RJCT",
#                 "Reason": "Account not found"
#             }, status=status.HTTP_404_NOT_FOUND)


# # -------------------------
# # 2. Initiate Debit API
# # -------------------------
# class InitiateDebitView(APIView):

#     def post(self, request):
#         # Extract debtor IBAN
#         debtor_iban = request.data.get('DbtrAcct', {}).get('Id', {}).get('IBAN')

#         # Extract instructed amount
#         instructed_amount = Decimal(
#             request.data.get('InstdAmt', {}).get('Value', 0)
#         )

#         # Extract currency
#         currency = request.data.get('InstdAmt', {}).get('Ccy', 'XAF')

#         # Extract or generate EndToEndId
#         end_to_end_id = request.data.get('PmtId', {}).get(
#             'EndToEndId', str(uuid.uuid4())
#         )

#         # Validate IBAN and amount
#         if not debtor_iban or instructed_amount <= 0:
#             return Response(
#                 {"Error": "2000", "Description": "Invalid IBAN or Amount", "Result": "FAILED"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         try:
#             # Fetch debtor account
#             account = Account.objects.get(iban=debtor_iban)

#             # Check sufficient balance
#             if account.balance < instructed_amount:
#                 return Response({
#                     "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                     "Acct": {"IBAN": debtor_iban, "Bal": float(account.balance)},
#                     "InstdAmt": float(instructed_amount),
#                     "TxSts": "RJCT",
#                     "Reason": "Insufficient funds"
#                 }, status=status.HTTP_400_BAD_REQUEST)

#             # Create pending transaction
#             transaction = Transaction.objects.create(
#                 debtor=account,
#                 instructed_amount=instructed_amount,
#                 currency=currency,
#                 end_to_end_id=end_to_end_id,
#                 transaction_number=str(uuid.uuid4())[:10],
#                 status='PDNG'
#             )

#             # Return pending response
#             return Response({
#                 "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                 "PmtId": {"EndToEndId": end_to_end_id},
#                 "TxSts": "PDNG",
#                 "bankOperationId": transaction.transaction_number
#             })

#         # Account not found
#         except Account.DoesNotExist:
#             return Response({
#                 "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                 "PmtId": {"EndToEndId": end_to_end_id},
#                 "TxSts": "RJCT",
#                 "Reason": "Account not found"
#             }, status=status.HTTP_404_NOT_FOUND)


# # -------------------------
# # 3. Payment Callback API
# # -------------------------
# class PaymentCallbackView(APIView):

#     def post(self, request):
#         # Extract EndToEndId
#         end_to_end_id = request.data.get('PmtId', {}).get('EndToEndId')

#         # Extract transaction status
#         status_code = request.data.get('TxSts', 'ACCP')

#         # Extract transaction fees
#         fees = Decimal(request.data.get('ChrgsInf', 0.0))

#         # Validate EndToEndId
#         if not end_to_end_id:
#             return Response(
#                 {"Error": "2000", "Description": "Missing EndToEndId", "Result": "FAILED"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         try:
#             # Retrieve transaction
#             transaction = Transaction.objects.get(end_to_end_id=end_to_end_id)

#             # Update transaction status and fees
#             transaction.status = status_code
#             transaction.fees = fees
#             transaction.save()

#             # Acknowledge callback
#             return Response({
#                 "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                 "PmtId": {"EndToEndId": end_to_end_id},
#                 "TxSts": status_code,
#                 "ProcessingStatus": "ACKNOWLEDGED"
#             })

#         # Transaction not found
#         except Transaction.DoesNotExist:
#             return Response({
#                 "GrpHdr": {"MsgId": str(uuid.uuid4()), "CreDtTm": datetime.now().isoformat()},
#                 "PmtId": {"EndToEndId": end_to_end_id},
#                 "TxSts": "RJCT",
#                 "Reason": "Transaction not found"
#             }, status=status.HTTP_404_NOT_FOUND)


# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from .models import Account, Transaction
# from decimal import Decimal
# import uuid
# from datetime import datetime

# # 1. Verify Account
# class VerifyAccountView(APIView):
#     def post(self, request):
#         rib = request.data.get('ribDebiteur')
#         try:
#             account = Account.objects.get(rib=rib)
#             if account.status != 'ACTIVE':
#                 return Response({
#                     "OK": "200",
#                     "AccountFound": "YES",
#                     "AccountStatus": account.status,
#                     "Result": "FAILED",
#                     "Description": f"Account is {account.status}"
#                 })
#             return Response({
#                 "OK": "200",
#                 "AccountFound": "YES",
#                 "AccountStatus": account.status,
#                 "AccountHolder": account.account_holder,
#                 "AccountNumber": account.rib,
#                 "Currency": account.currency,
#                 "AvailableBalance": account.balance,
#                 "AccountBalance": account.balance,
#                 "CanDebit": "YES",
#                 "Description": "Account verified and active",
#                 "Result": "Success"
#             })
#         except Account.DoesNotExist:
#             return Response({
#                 "Error": "2001",
#                 "Description": "Account not found",
#                 "AccountFound": "NO",
#                 "Result": "FAILED"
#             }, status=status.HTTP_404_NOT_FOUND)

# # 2. Initiate Debit
# class InitiateDebitView(APIView):
#     def post(self, request):
#         rib = request.data.get('ribDebiteur')
#         amount_total = Decimal(request.data.get('montantTotal', 0))
#         end_to_end_id = request.data.get('endToEndId', str(uuid.uuid4()))
#         try:
#             account = Account.objects.get(rib=rib)
#             if account.balance < amount_total:
#                 return Response({
#                     "Error": "2005",
#                     "Description": "Insufficient funds",
#                     "AccountBalance": account.balance,
#                     "RequiredAmount": amount_total,
#                     "Shortfall": amount_total - account.balance,
#                     "Result": "FAILED"
#                 }, status=status.HTTP_400_BAD_REQUEST)
            
#             transaction = Transaction.objects.create(
#                 debitor=account,
#                 amount_total=amount_total,
#                 currency=account.currency,
#                 end_to_end_id=end_to_end_id,
#                 transaction_number=str(uuid.uuid4())[:10],
#                 status='PENDING'
#             )
#             return Response({
#                 "OK": "200",
#                 "Description": "Payment order initiated successfully",
#                 "Result": "Success",
#                 "endToEndId": end_to_end_id,
#                 "bankOperationId": transaction.transaction_number
#             })
#         except Account.DoesNotExist:
#             return Response({
#                 "Error": "2001",
#                 "Description": "Account not found",
#                 "Result": "FAILED"
#             }, status=status.HTTP_404_NOT_FOUND)

# # 3. Payment Callback
# class PaymentCallbackView(APIView):
#     def post(self, request):
#         end_to_end_id = request.data.get('endToEndId')
#         try:
#             transaction = Transaction.objects.get(end_to_end_id=end_to_end_id)
#             transaction.status = request.data.get('status', 'SETTLED')
#             transaction.fees = Decimal(request.data.get('fraisBancaires', 0.0))
#             transaction.save()
#             return Response({
#                 "status": "OK",
#                 "message": "Payment callback received and processed",
#                 "endToEndId": end_to_end_id,
#                 "processingStatus": "ACKNOWLEDGED",
#                 "timestamp": datetime.now().isoformat()
#             })
#         except Transaction.DoesNotExist:
#             return Response({
#                 "status": "FAILED",
#                 "message": "Transaction not found",
#                 "endToEndId": end_to_end_id
#             }, status=status.HTTP_404_NOT_FOUND)
# # from django.shortcuts import render

# # # Create your views here.
# # # banking/views.py
# # from rest_framework.views import APIView
# # from rest_framework.response import Response
# # from rest_framework import status
# # from .models import Account, Transaction, Beneficiary
# # import uuid
# # from datetime import datetime, timedelta

# # # 1. Verify Account
# # class VerifyAccountView(APIView):
# #     def post(self, request):
# #         rib = request.data.get('ribDebiteur')
# #         try:
# #             account = Account.objects.get(rib=rib)
# #             if account.status != 'ACTIVE':
# #                 return Response({
# #                     "OK": "200",
# #                     "AccountFound": "YES",
# #                     "AccountStatus": account.status,
# #                     "Result": "FAILED",
# #                     "Description": f"Account is {account.status}"
# #                 })
# #             return Response({
# #                 "OK": "200",
# #                 "AccountFound": "YES",
# #                 "AccountStatus": account.status,
# #                 "AccountHolder": account.account_holder,
# #                 "AccountNumber": account.rib,
# #                 "Currency": account.currency,
# #                 "AvailableBalance": account.balance,
# #                 "AccountBalance": account.balance,
# #                 "CanDebit": "YES",
# #                 "Description": "Account verified and active",
# #                 "Result": "Success"
# #             })
# #         except Account.DoesNotExist:
# #             return Response({
# #                 "Error": "2001",
# #                 "Description": "Account not found",
# #                 "AccountFound": "NO",
# #                 "Result": "FAILED"
# #             }, status=status.HTTP_401_UNAUTHORIZED)

# # # 2. Initiate Debit
# # class InitiateDebitView(APIView):
# #     def post(self, request):
# #         rib = request.data.get('ribDebiteur')
# #         amount_total = request.data.get('montantTotal')
# #         end_to_end_id = request.data.get('endToEndId', str(uuid.uuid4()))
# #         try:
# #             account = Account.objects.get(rib=rib)
# #             if account.balance < amount_total:
# #                 return Response({
# #                     "Error": "2005",
# #                     "Description": "Insufficient funds",
# #                     "AccountBalance": account.balance,
# #                     "RequiredAmount": amount_total,
# #                     "Shortfall": amount_total - account.balance,
# #                     "Result": "FAILED"
# #                 }, status=status.HTTP_400_BAD_REQUEST)
            
# #             transaction = Transaction.objects.create(
# #                 debitor=account,
# #                 amount_total=amount_total,
# #                 currency=account.currency,
# #                 end_to_end_id=end_to_end_id,
# #                 transaction_number=str(uuid.uuid4())[:10],
# #                 status='PENDING'
# #             )
# #             return Response({
# #                 "OK": "200",
# #                 "Description": "Payment order initiated successfully",
# #                 "Result": "Success",
# #                 "endToEndId": end_to_end_id,
# #                 "bankOperationId": transaction.transaction_number
# #             })
# #         except Account.DoesNotExist:
# #             return Response({
# #                 "Error": "2001",
# #                 "Description": "Account not found",
# #                 "Result": "FAILED"
# #             }, status=status.HTTP_401_UNAUTHORIZED)

# # # 3. Payment Callback
# # class PaymentCallbackView(APIView):
# #     def post(self, request):
# #         end_to_end_id = request.data.get('endToEndId')
# #         try:
# #             transaction = Transaction.objects.get(end_to_end_id=end_to_end_id)
# #             transaction.status = request.data.get('status', 'SETTLED')
# #             transaction.fees = request.data.get('fraisBancaires', 0)
# #             transaction.save()
# #             return Response({
# #                 "status": "OK",
# #                 "message": "Payment callback received and processed",
# #                 "endToEndId": end_to_end_id,
# #                 "processingStatus": "ACKNOWLEDGED",
# #                 "timestamp": datetime.now().isoformat()
# #             })
# #         except Transaction.DoesNotExist:
# #             return Response({
# #                 "status": "FAILED",
# #                 "message": "Transaction not found",
# #                 "endToEndId": end_to_end_id
# #             }, status=status.HTTP_404_NOT_FOUND)
