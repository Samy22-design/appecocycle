from django.contrib import admin
from .models import Account, Transaction  # Remplacez par les vrais noms de vos modèles
# Register your models here.
admin.site.register(Account)
admin.site.register(Transaction)