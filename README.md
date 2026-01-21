<<<<<<< HEAD
Client (Mobile / Fintech / Bank)
        │
        ▼
JWT Authentication (SimpleJWT)
        │
        ▼
VerifyAccount API
        │
        ├── Account ACTIVE → ACCP
        └── Account NOT ACTIVE → RJCT
        │
        ▼
InitiateDebit API
        │
        ├── Check balance
        ├── Atomic transaction
        │     ├── Debit account
        │     ├── Create ledger entry
        │     └── Create transaction record
        │
        ▼
Transaction Accepted (ACCP)
        │
        ▼
PaymentCallback API
        │
        ├── Update transaction status
        │     ├── ACCP
        │     ├── RJCT
        │     └── PDNG
        │
        ▼
Final Transaction State
=======
api/token/
api/token/refresh/
http://127.0.0.1:8000/api/payments/initiate/
POST http://127.0.0.1:8000/api/accounts/verify/
http://127.0.0.1:8000/api/callbacks/payment-status/


>>>>>>> 1f52865cd9666af5f8279b71c3e2503eb51d14bc
