from decimal import Decimal
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class SubCategory(models.Model):
    """User-managed subcategories strictly locked to Expenses or Savings."""

    class MainCategory(models.TextChoices):
        EXPENSE = 'EXPENSE', 'Expenses'
        SAVING = 'SAVING', 'Savings'

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subcategories',
    )
    main_category = models.CharField(
        max_length=10,
        choices=MainCategory.choices,
    )
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['main_category', 'name']
        verbose_name_plural = 'Subcategories'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'main_category', 'name'],
                name='unique_user_subcategory',
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.get_main_category_display()})"


class Income(models.Model):
    """Supporting income records (kept separate from the two main categories)."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='incomes',
    )
    source = models.CharField(max_length=100)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.source} - ₹{self.amount} ({self.date})"


class Expense(models.Model):
    """Individual expense records linked to an Expense subcategory."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='expenses',
    )
    subcategory = models.ForeignKey(
        SubCategory,
        on_delete=models.PROTECT,
        related_name='expenses',
        limit_choices_to={'main_category': SubCategory.MainCategory.EXPENSE},
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    date = models.DateField()
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def clean(self):
        if self.subcategory_id:
            if self.subcategory.main_category != SubCategory.MainCategory.EXPENSE:
                raise ValidationError(
                    {'subcategory': 'Please select a subcategory under Expenses.'}
                )
            if self.user_id and self.subcategory.user_id != self.user_id:
                raise ValidationError(
                    {'subcategory': 'Selected subcategory does not belong to this user.'}
                )

    def __str__(self):
        return f"{self.subcategory.name} - ₹{self.amount} ({self.date})"


class SavingsGoal(models.Model):
    """Target savings goals tracked with progress charts."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='savings_goals',
    )
    name = models.CharField(max_length=100)
    target_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    target_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['target_date', 'name']

    def __str__(self):
        return f"{self.name} (Target: ₹{self.target_amount})"


class SavingTransaction(models.Model):
    """Records both savings contributions (deposits) and withdrawals."""

    class TransactionType(models.TextChoices):
        CONTRIBUTION = 'CONTRIBUTION', 'Contribution'
        WITHDRAWAL = 'WITHDRAWAL', 'Withdrawal'

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='saving_transactions',
    )
    subcategory = models.ForeignKey(
        SubCategory,
        on_delete=models.PROTECT,
        related_name='saving_transactions',
        limit_choices_to={'main_category': SubCategory.MainCategory.SAVING},
    )
    goal = models.ForeignKey(
        SavingsGoal,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions',
    )
    transaction_type = models.CharField(
        max_length=15,
        choices=TransactionType.choices,
        default=TransactionType.CONTRIBUTION,
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    date = models.DateField()
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def clean(self):
        if self.subcategory_id:
            if self.subcategory.main_category != SubCategory.MainCategory.SAVING:
                raise ValidationError(
                    {'subcategory': 'Please select a subcategory under Savings.'}
                )
            if self.user_id and self.subcategory.user_id != self.user_id:
                raise ValidationError(
                    {'subcategory': 'Selected subcategory does not belong to this user.'}
                )
        if self.goal_id and self.user_id and self.goal.user_id != self.user_id:
            raise ValidationError(
                {'goal': 'Selected savings goal does not belong to this user.'}
            )

    def __str__(self):
        return f"{self.get_transaction_type_display()}: {self.subcategory.name} - ₹{self.amount}"