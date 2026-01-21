from rest_framework import serializers
from .models import Account, Transaction, LedgerEntry

# -----------------------------
# Account Serializer
# -----------------------------
class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = '__all__'                      # Expose all fields
        read_only_fields = ['balance']          # Prevent manual balance edits


# -----------------------------
# Ledger Entry Serializer
# -----------------------------
class LedgerEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = LedgerEntry
        fields = '__all__'                      # Include transaction_number
        read_only_fields = ['timestamp']        # Timestamp auto-generated


# -----------------------------
# Transaction Serializer
# -----------------------------
class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'                      # All ISO-style fields
        read_only_fields = [
            'status',
            'transaction_number',
            'created_at',
            'updated_at'
        ]


# from rest_framework import serializers
# from .models import Account, Beneficiary, Transaction, LedgerEntry

# # -----------------------------
# # Serializer for Account model
# # -----------------------------


# class AccountSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Account
#         fields = '__all__'  # Include all fields (IBAN, holder name, balance, status, etc.)
#         read_only_fields = ['balance']  # Prevent clients from modifying balance directly


# # -----------------------------
# # Serializer for Beneficiary model
# # -----------------------------
# class BeneficiarySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Beneficiary
#         fields = '__all__'  # IBAN and name
        

# # -----------------------------
# # Serializer for Ledger Entry (for bookkeeping)
# # -----------------------------
# class LedgerEntrySerializer(serializers.ModelSerializer):
#     account = AccountSerializer(read_only=True)  # Nested serializer to show account details

#     class Meta:
#         model = LedgerEntry
#         fields = '__all__'  # Include debit, credit, description, timestamp
#         read_only_fields = ['account', 'timestamp']  # Prevent client from modifying ledger entries


# # -----------------------------
# # Serializer for Transaction model (ISO 20022)
# # -----------------------------
# class TransactionSerializer(serializers.ModelSerializer):
#     debtor = AccountSerializer(read_only=True)          # Nested account info for debtor
#     beneficiary = BeneficiarySerializer(read_only=True) # Nested beneficiary info

#     class Meta:
#         model = Transaction
#         fields = '__all__'  # Include all transaction details (amount, fees, status, timestamps)
#         read_only_fields = ['status', 'transaction_number', 'created_at', 'updated_at']
#         # Only allow API to submit instructed_amount and beneficiary for safety


# # -----------------------------
# # Serializer for Account Verification API
# # (Maps ISO 20022 JSON request)
# # -----------------------------
# class VerifyAccountSerializer(serializers.Serializer):
#     DbtrAcct = serializers.DictField(child=serializers.DictField())
#     # Example request structure:
#     # {
#     #   "DbtrAcct": {
#     #       "Id": {
#     #           "IBAN": "XAF1234567890"
#     #       }
#     #   }
#     # }


# # -----------------------------
# # Serializer for Initiate Debit API
# # (Maps ISO 20022 JSON request)
# # -----------------------------
# class InitiateDebitSerializer(serializers.Serializer):
#     DbtrAcct = serializers.DictField(child=serializers.DictField())
#     CdtrAcct = serializers.DictField(child=serializers.DictField(), required=False)
#     InstdAmt = serializers.DictField(child=serializers.CharField())
#     PmtId = serializers.DictField(child=serializers.CharField(), required=False)
#     # Example request structure:
#     # {
#     #   "DbtrAcct": {"Id": {"IBAN": "DE89370400440532013000"}},
#     #   "CdtrAcct": {"Id": {"IBAN": "FR7630006000011234567890189"}},
#     #   "InstdAmt": {"Value": "1000", "Ccy": "EUR"},
#     #   "PmtId": {"EndToEndId": "E2E123456789"}
#     # }


# from rest_framework import serializers
# from .models import Account, Transaction, Beneficiary

# # Serializer for Account model


# class AccountSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Account             # Model to serialize
#         fields = '__all__'          # Include all fields


# # Serializer for Beneficiary model
# class BeneficiarySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Beneficiary
#         fields = '__all__'


# # Serializer for Transaction model
# class TransactionSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Transaction
#         fields = '__all__'
