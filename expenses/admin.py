from django.contrib import admin
from .models import Category, Transaction, Budget


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "category_type", "user", "created_at")
    list_filter = ("category_type",)
    search_fields = ("name",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("title", "amount", "transaction_type", "category", "user", "date")
    list_filter = ("transaction_type", "date")
    search_fields = ("title", "notes")


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ("category", "amount", "month", "year", "user")
    list_filter = ("month", "year")