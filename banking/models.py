from rest_framework import generics
from django.db import models                     # Django ORM base
from decimal import Decimal                      # Precise decimal calculations
from django.db import transaction
from django.core.exceptions import ValidationError
# ----------------------------------
# Bank Account model (Debtor account)
# ----------------------------------


class Account(models.Model):
    iban = models.CharField(max_length=34, unique=True)   # IBAN (ISO 20022)
    account_holder = models.CharField(max_length=100)     # Account owner name
    currency = models.CharField(max_length=3, default='XAF')  # ISO 4217 currency
    balance = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=Decimal('0.00')  # ✅ safer
    )                                                     # Account balance
    status = models.CharField(
        max_length=10,
        choices=[
            ('ACTIVE', 'Active'),
            ('INACTIVE', 'Inactive'),
            ('SUSPENDED', 'Suspended')
        ]
    )                                                     # Account status

    def __str__(self):
        return f"{self.iban} - {self.account_holder}"     # Human-readable display
    def transfer(self, target_account, amount):
        if self.balance < amount:
            raise ValidationError("Solde insuffisant pour ce virement.")
    
        with transaction.atomic():
            self.balance -= amount
            target_account.balance += amount
            self.save()
            target_account.save()
        # Optionnel : Créer un objet Transaction ici pour l'historique    


# ----------------------------------
# Ledger Entry model (Accounting book)
# ----------------------------------
class LedgerEntry(models.Model):
    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name='ledger'
    )                                                     # Linked account

    transaction_number = models.CharField(
        max_length=50
    )                                                     # Internal bank reference

    debit = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=0
    )                                                     # Debit amount

    credit = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=0
    )                                                     # Credit amount

    description = models.CharField(max_length=255)        # Entry description
    timestamp = models.DateTimeField(auto_now_add=True)   # Entry time

    def __str__(self):
        return f"{self.transaction_number} | D:{self.debit} C:{self.credit}"
        with transaction.atomic():
            # 1. Mise à jour des soldes
            self.balance -= amount
            target_account.balance += amount
            self.save()
            target_account.save()

            # 2. Création du reçu dans le Grand Livre (Ledger)
            from .models import LedgerEntry # Import local pour éviter les imports circulaires
            LedgerEntry.objects.create(
                account=self,
                amount=-amount, # Négatif car l'argent sort
                description=f"Virement vers {target_account.iban}"
            )
            LedgerEntry.objects.create(
                account=target_account,
                amount=amount, # Positif car l'argent entre
                description=f"Virement reçu de {self.iban}"
            )


# ----------------------------------
# Transaction model (ISO 20022 style)
# ----------------------------------
class Transaction(models.Model):
    end_to_end_id = models.CharField(
        max_length=50,
        unique=True
    )                                                     # ISO 20022 EndToEndId

    transaction_number = models.CharField(
        max_length=50,
        unique=True
    )                                                     # Internal bank ID

    debtor = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name='transactions'
    )                                                     # Debtor account

    beneficiary = models.CharField(
        max_length=34
    )                                                     # Beneficiary IBAN (ISO)

    instructed_amount = models.DecimalField(
        max_digits=20,
        decimal_places=2
    )                                                     # Transaction amount

    currency = models.CharField(
        max_length=3,
        default='XAF'
    )                                                     # Currency code

    fees = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=0
    )                                                     # Transaction fees

    status = models.CharField(
        max_length=20,
        choices=[
            ('PDNG', 'Pending'),
            ('ACCP', 'Accepted'),
            ('RJCT', 'Rejected')
        ],
        default='PDNG'
    )                                                     # Transaction status

    created_at = models.DateTimeField(auto_now_add=True)  # Creation time
    updated_at = models.DateTimeField(auto_now=True)      # Update time

    def __str__(self):
        return f"{self.end_to_end_id} - {self.status}"


# from django.db import models
# from decimal import Decimal

# # -----------------------------
# # Bank Account model
# # -----------------------------


# class Account(models.Model):
#     iban = models.CharField(max_length=34, unique=True)          # IBAN (ISO 20022 standard)
#     account_holder = models.CharField(max_length=100)            # Name of account holder
#     currency = models.CharField(max_length=3, default='XAF')     # ISO 4217 currency code
#     balance = models.DecimalField(max_digits=20, decimal_places=2) # Current balance
#     status = models.CharField(
#         max_length=10,
#         choices=[('ACTIVE', 'Active'), ('INACTIVE', 'Inactive'), ('SUSPENDED', 'Suspended')]
#     )                                                             # Account status

#     def __str__(self):
#         return f"{self.iban} - {self.account_holder}"


# # -----------------------------
# # Beneficiary (creditor)
# # -----------------------------
# class Beneficiary(models.Model):
#     iban = models.CharField(max_length=34, unique=True)          # IBAN of beneficiary
#     name = models.CharField(max_length=100)                      # Name of beneficiary

#     def __str__(self):
#         return f"{self.iban} - {self.name}"


# # -----------------------------
# # Ledger model for bookkeeping
# # -----------------------------
# class LedgerEntry(models.Model):
#     account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='ledger')
#     debit = models.DecimalField(max_digits=20, decimal_places=2, default=0)  # Debit amount
#     credit = models.DecimalField(max_digits=20, decimal_places=2, default=0) # Credit amount
#     description = models.CharField(max_length=255)                             # Transaction description
#     timestamp = models.DateTimeField(auto_now_add=True)                        # Time of entry

#     def __str__(self):
#         return f"{self.account.account_holder} | D:{self.debit} C:{self.credit}"


# # -----------------------------
# # Transaction model (ISO 20022)
# # -----------------------------
# class Transaction(models.Model):
#     end_to_end_id = models.CharField(max_length=50, unique=True)  # ISO 20022 EndToEndId
#     debtor = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions') # Debtor account
#     beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='transactions', null=True, blank=True) # Creditor
#     instructed_amount = models.DecimalField(max_digits=20, decimal_places=2)  # Amount instructed
#     currency = models.CharField(max_length=3, default='XAF')       # Transaction currency
#     fees = models.DecimalField(max_digits=20, decimal_places=2, default=0.0) # Transaction fees
#     status = models.CharField(
#         max_length=20,
#         choices=[('PDNG', 'Pending'), ('ACCP', 'Accepted'), ('RJCT', 'Rejected')],
#         default='PDNG'
#     )                                                               # Transaction status
#     transaction_number = models.CharField(max_length=50, null=True, blank=True) # Internal bank ref
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"{self.end_to_end_id} - {self.debtor.account_holder} - {self.status}"


# from django.db import models

# # Bank account model


# class Account(models.Model):
#     # IBAN number (ISO 20022 standard identifier)
#     iban = models.CharField(max_length=34, unique=True)

#     # Account holder name
#     account_holder = models.CharField(max_length=100)

#     # Currency code (ISO 4217)
#     currency = models.CharField(max_length=3, default='XAF')

#     # Account balance
#     balance = models.DecimalField(max_digits=20, decimal_places=2)

#     # Account status
#     status = models.CharField(
#         max_length=10,
#         choices=[('ACTIVE', 'Active'), ('INACTIVE', 'Inactive'), ('SUSPENDED', 'Suspended')]
#     )

#     # String representation
#     def __str__(self):
#         return f"{self.iban} - {self.account_holder}"

# # Beneficiary model
# # Represents a payment beneficiary / creditor in the banking system


# class Beneficiary(models.Model):

#     # IBAN of the beneficiary (ISO 20022 standard identifier)
#     # max_length=34 → maximum length of an IBAN
#     # unique=True → no two beneficiaries can have the same IBAN
#     iban = models.CharField(max_length=34, unique=True)

#     # Name of the beneficiary (person or organization)
#     # max_length=100 → limits stored characters
#     name = models.CharField(max_length=100)

#     # String representation of the object
#     # This is what appears in Django Admin and logs
#     def __str__(self):
#         # Returns a readable format: "IBAN - Name"
#         return f"{self.iban} - {self.name}"
    

# # Transaction model
# class Transaction(models.Model):
#     # Unique payment identifier (ISO 20022 EndToEndId)
#     end_to_end_id = models.CharField(max_length=50, unique=True)

#     # Debtor account (many transactions per account)
#     debtor = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')

#     # Amount instructed for debit
#     instructed_amount = models.DecimalField(max_digits=20, decimal_places=2)

#     # Currency of the transaction
#     currency = models.CharField(max_length=3, default='XAF')
    
#     # Link to the beneficiary (creditor)
#     # One beneficiary can receive many transactions
#     beneficiary = models.ForeignKey(
#         Beneficiary,
#         on_delete=models.CASCADE,   # delete transactions if beneficiary is removed
#         related_name="transactions",  # allows beneficiary.transactions.all()
#         null=True,   # allow NULL temporarily
#         blank=True  # allow blank in forms/admin
#     )

#     # Transaction status
#     status = models.CharField(
#         max_length=20,
#         choices=[('PDNG', 'Pending'), ('ACCP', 'Accepted'), ('RJCT', 'Rejected')],
#         default='PDNG'
#     )

#     # Timestamp when created
#     created_at = models.DateTimeField(auto_now_add=True)

#     # Timestamp when last updated
#     updated_at = models.DateTimeField(auto_now=True)

#     # Internal bank transaction number
#     transaction_number = models.CharField(max_length=50, null=True, blank=True)

#     # Transaction fees
#     fees = models.DecimalField(max_digits=20, decimal_places=2, default=0.0)

#     # String representation
#     def __str__(self):
#         return f"{self.end_to_end_id} - {self.debtor.account_holder} - {self.status}"

    
# from django.db import models

# class Account(models.Model):
#     rib = models.CharField(max_length=34, unique=True)
#     account_holder = models.CharField(max_length=100)
#     currency = models.CharField(max_length=3, default='XAF')
#     balance = models.DecimalField(max_digits=20, decimal_places=2)
#     status = models.CharField(
#         max_length=10,
#         choices=[('ACTIVE', 'Active'), ('INACTIVE', 'Inactive'), ('SUSPENDED', 'Suspended')]
#     )

#     def __str__(self):
#         return f"{self.rib} - {self.account_holder}"

# class Beneficiary(models.Model):
#     rib = models.CharField(max_length=34, unique=True)
#     name = models.CharField(max_length=100)

#     def __str__(self):
#         return f"{self.rib} - {self.name}"

# class Transaction(models.Model):
#     end_to_end_id = models.CharField(max_length=50, unique=True)
#     debitor = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
#     amount_total = models.DecimalField(max_digits=20, decimal_places=2)
#     currency = models.CharField(max_length=3, default='XAF')
#     status = models.CharField(
#         max_length=20,
#         choices=[('PENDING', 'Pending'), ('SETTLED', 'Settled'), ('REJECTED', 'Rejected')],
#         default='PENDING'
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     transaction_number = models.CharField(max_length=50, null=True, blank=True)
#     fees = models.DecimalField(max_digits=20, decimal_places=2, default=0.0)

#     def __str__(self):
#         return f"{self.end_to_end_id} - {self.debitor.account_holder} - {self.status}"


# # from django.db import models

# # Create your models here.
# # banking/models.py
# from django.db import models

# class Account(models.Model):
#     rib = models.CharField(max_length=34, unique=True)
#     account_holder = models.CharField(max_length=100)
#     currency = models.CharField(max_length=3, default='XAF')
#     balance = models.DecimalField(max_digits=20, decimal_places=2)
#     status = models.CharField(max_length=10, choices=[('ACTIVE', 'Active'), ('INACTIVE', 'Inactive'), ('SUSPENDED', 'Suspended')])

#     def __str__(self):
#         return f"{self.rib} - {self.account_holder}"

# class Beneficiary(models.Model):
#     rib = models.CharField(max_length=34, unique=True)
#     name = models.CharField(max_length=100)

#     def __str__(self):
#         return f"{self.rib} - {self.name}"

# class Transaction(models.Model):
#     end_to_end_id = models.CharField(max_length=50, unique=True)
#     debitor = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
#     amount_total = models.DecimalField(max_digits=20, decimal_places=2)
#     currency = models.CharField(max_length=3, default='XAF')
#     status = models.CharField(max_length=20, choices=[('PENDING', 'Pending'), ('SETTLED', 'Settled'), ('REJECTED', 'Rejected')], default='PENDING')
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     transaction_number = models.CharField(max_length=50, null=True, blank=True)
#     fees = models.DecimalField(max_digits=20, decimal_places=2, default=0)
