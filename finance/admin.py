from django.contrib import admin
from .models import SubCategory, Income, Expense, SavingsGoal, SavingTransaction


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'main_category', 'user', 'created_at')
    list_filter = ('main_category', 'user')
    search_fields = ('name',)


@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
    list_display = ('source', 'amount', 'date', 'user')
    list_filter = ('date', 'user')
    search_fields = ('source', 'notes')


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('subcategory', 'amount', 'date', 'user', 'description')
    list_filter = ('date', 'subcategory', 'user')
    search_fields = ('description',)


@admin.register(SavingsGoal)
class SavingsGoalAdmin(admin.ModelAdmin):
    list_display = ('name', 'target_amount', 'target_date', 'user')
    list_filter = ('user',)
    search_fields = ('name',)


@admin.register(SavingTransaction)
class SavingTransactionAdmin(admin.ModelAdmin):
    list_display = ('subcategory', 'transaction_type', 'amount', 'goal', 'date', 'user')
    list_filter = ('transaction_type', 'date', 'user')
    search_fields = ('notes',)