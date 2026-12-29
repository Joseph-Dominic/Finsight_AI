import re
from django import forms
from .models import SubCategory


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