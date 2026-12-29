import re
from django import forms
from .models import SubCategory
from datetime import date
from decimal import Decimal
import re
from django import forms
from django.utils import timezone
from .models import Income, SubCategory
from .models import Expense, Income, SubCategory


class SubCategoryForm(forms.ModelForm):
    class Meta:
        model = SubCategory
        fields = ['main_category', 'name']
        labels = {
            'main_category': 'Main Category (Fixed)',
            'name': 'Subcategory Name',
        }
        widgets = {
            'main_category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Food, Petrol, EMI, Emergency Fund',
                'minlength': '2',
                'maxlength': '100',
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if len(name) < 2:
            raise forms.ValidationError('Subcategory name must be at least 2 characters long.')
        if not re.fullmatch(r'[A-Za-z0-9 &/\-]+', name):
            raise forms.ValidationError(
                'Use only letters, numbers, spaces, and &, -, or /.'
            )
        return name

    def clean(self):
        cleaned_data = super().clean()
        main_category = cleaned_data.get('main_category')
        name = cleaned_data.get('name')

        # 1. Block case-insensitive duplicates across BOTH Expenses and Savings
        if self.user and name:
            duplicate_qs = SubCategory.objects.filter(
                user=self.user,
                name__iexact=name,
            )
            if self.instance.pk:
                duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)

            existing = duplicate_qs.first()
            if existing:
                self.add_error(
                    'name',
                    f'You already have a "{existing.name}" subcategory under '
                    f'{existing.get_main_category_display()}.',
                )

        # 2. Prevent switching main_category if transactions already use this subcategory
        if self.instance.pk and main_category and main_category != self.instance.main_category:
            if self.instance.expenses.exists() or self.instance.saving_transactions.exists():
                self.add_error(
                    'main_category',
                    'Cannot change main category while records are linked to this subcategory.',
                )

        return cleaned_data
    
class IncomeForm(forms.ModelForm):
    confirm_duplicate = forms.BooleanField(
        required=False,
        label='Yes, this is a separate transaction — save anyway',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = Income
        fields = ['source', 'amount', 'date', 'notes']
        labels = {
            'source': 'Income Source',
            'amount': 'Amount (₹)',
            'date': 'Date Received',
            'notes': 'Notes (Optional)',
        }
        widgets = {
            'source': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Salary, Freelance, Allowance, Internship Stipend',
                'minlength': '2',
                'maxlength': '100',
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0.01',
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional details (e.g., December stipend)',
                'maxlength': '500',
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.duplicate_warning = None

        today = timezone.localdate()
        self.fields['date'].widget.attrs['max'] = today.isoformat()
        if not self.instance.pk:
            self.initial.setdefault('date', today)

    def clean_source(self):
        source = self.cleaned_data['source'].strip()
        if len(source) < 2:
            raise forms.ValidationError('Income source must be at least 2 characters long.')
        if not re.fullmatch(r'[A-Za-z0-9 &/\-\.\(\)]+', source):
            raise forms.ValidationError(
                'Use only letters, numbers, spaces, and basic punctuation (&, -, /, ., ()).'
            )
        return source

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is None or amount <= Decimal('0.00'):
            raise forms.ValidationError('Amount must be greater than ₹0.00.')
        if amount > Decimal('999999999.99'):
            raise forms.ValidationError('Amount is too large. Please enter a realistic value.')
        return amount

    def clean_date(self):
        income_date = self.cleaned_data.get('date')
        today = timezone.localdate()
        if income_date and income_date > today:
            raise forms.ValidationError('Income date cannot be in the future.')
        if income_date and income_date < date(2000, 1, 1):
            raise forms.ValidationError('Please enter a date from the year 2000 onwards.')
        return income_date

    def clean_notes(self):
        notes = self.cleaned_data.get('notes', '').strip()
        if len(notes) > 500:
            raise forms.ValidationError('Notes cannot exceed 500 characters.')
        return notes

    def clean(self):
        cleaned_data = super().clean()
        source = cleaned_data.get('source')
        amount = cleaned_data.get('amount')
        income_date = cleaned_data.get('date')
        confirm_duplicate = cleaned_data.get('confirm_duplicate')

        if self.user and source and amount and income_date and not confirm_duplicate:
            duplicate_qs = Income.objects.filter(
                user=self.user,
                source__iexact=source,
                amount=amount,
                date=income_date,
            )
            if self.instance.pk:
                duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)

            if duplicate_qs.exists():
                self.duplicate_warning = (
                    f'A matching income record ("{source}" — ₹{amount:.2f} on '
                    f'{income_date.strftime("%d %b %Y")}) already exists.'
                )
                raise forms.ValidationError(self.duplicate_warning)

        return cleaned_data
    
class ExpenseForm(forms.ModelForm):
    confirm_duplicate = forms.BooleanField(
        required=False,
        label='Yes, this is a separate transaction — save anyway',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = Expense
        fields = ['subcategory', 'amount', 'date', 'description']
        labels = {
            'subcategory': 'Expense Subcategory',
            'amount': 'Amount (₹)',
            'date': 'Date Spent',
            'description': 'Description (Optional)',
        }
        widgets = {
            'subcategory': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0.01',
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'description': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Lunch at canteen, Fuel refill',
                'maxlength': '255',
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.duplicate_warning = None
        self.fields['subcategory'].empty_label = '-- Select expense subcategory --'

        # Restrict dropdown strictly to this user's Expenses subcategories
        if user is not None:
            if not self.instance.pk:
                # Attach user before Model.clean() runs during form.is_valid()
                self.instance.user = user
            self.fields['subcategory'].queryset = SubCategory.objects.filter(
                user=user,
                main_category=SubCategory.MainCategory.EXPENSE,
            ).order_by('name')
        else:
            self.fields['subcategory'].queryset = SubCategory.objects.none()

        today = timezone.localdate()
        self.fields['date'].widget.attrs['max'] = today.isoformat()
        if not self.instance.pk:
            self.initial.setdefault('date', today)

    def clean_subcategory(self):
        subcategory = self.cleaned_data.get('subcategory')
        if subcategory and self.user:
            if subcategory.user != self.user:
                raise forms.ValidationError('Please select one of your own subcategories.')
            if subcategory.main_category != SubCategory.MainCategory.EXPENSE:
                raise forms.ValidationError('Only Expenses subcategories can be used here.')
        return subcategory

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is None or amount <= Decimal('0.00'):
            raise forms.ValidationError('Amount must be greater than ₹0.00.')
        if amount > Decimal('999999999.99'):
            raise forms.ValidationError('Amount is too large. Please enter a realistic value.')
        return amount

    def clean_date(self):
        expense_date = self.cleaned_data.get('date')
        today = timezone.localdate()
        if expense_date and expense_date > today:
            raise forms.ValidationError('Expense date cannot be in the future.')
        if expense_date and expense_date < date(2000, 1, 1):
            raise forms.ValidationError('Please enter a date from the year 2000 onwards.')
        return expense_date

    def clean_description(self):
        description = self.cleaned_data.get('description', '').strip()
        if len(description) > 255:
            raise forms.ValidationError('Description cannot exceed 255 characters.')
        return description

    def clean(self):
        cleaned_data = super().clean()
        subcategory = cleaned_data.get('subcategory')
        amount = cleaned_data.get('amount')
        expense_date = cleaned_data.get('date')
        description = cleaned_data.get('description', '')
        confirm_duplicate = cleaned_data.get('confirm_duplicate')

        if self.user and subcategory and amount and expense_date and not confirm_duplicate:
            duplicate_qs = Expense.objects.filter(
                user=self.user,
                subcategory=subcategory,
                amount=amount,
                date=expense_date,
                description__iexact=description,
            )
            if self.instance.pk:
                duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)

            if duplicate_qs.exists():
                desc_note = f' — "{description}"' if description else ''
                self.duplicate_warning = (
                    f'A matching expense ({subcategory.name}{desc_note}, ₹{amount:.2f} on '
                    f'{expense_date.strftime("%d %b %Y")}) already exists.'
                )
                raise forms.ValidationError(self.duplicate_warning)

        return cleaned_data