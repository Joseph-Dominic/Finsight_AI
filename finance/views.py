from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from .forms import SubCategoryForm
from .models import SubCategory
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError, Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import IncomeForm, SubCategoryForm
from .models import Income, SubCategory


@login_required
def dashboard(request):
    return render(request, 'finance/dashboard.html')


@login_required
def subcategory_list(request):
    expense_subcategories = SubCategory.objects.filter(
        user=request.user,
        main_category=SubCategory.MainCategory.EXPENSE,
    )
    saving_subcategories = SubCategory.objects.filter(
        user=request.user,
        main_category=SubCategory.MainCategory.SAVING,
    )
    context = {
        'expense_subcategories': expense_subcategories,
        'saving_subcategories': saving_subcategories,
    }
    return render(request, 'finance/subcategory_list.html', context)


@login_required
def subcategory_create(request):
    if request.method == 'POST':
        form = SubCategoryForm(request.POST, user=request.user)
        if form.is_valid():
            subcategory = form.save(commit=False)
            subcategory.user = request.user
            subcategory.save()
            messages.success(request, f'Subcategory "{subcategory.name}" added successfully.')
            return redirect('subcategory_list')
    else:
        form = SubCategoryForm(user=request.user)

    return render(request, 'finance/subcategory_form.html', {
        'form': form,
        'page_title': 'Add Subcategory',
        'button_text': 'Save Subcategory',
    })


@login_required
def subcategory_update(request, pk):
    subcategory = get_object_or_404(SubCategory, pk=pk, user=request.user)
    if request.method == 'POST':
        form = SubCategoryForm(request.POST, instance=subcategory, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Subcategory "{subcategory.name}" updated successfully.')
            return redirect('subcategory_list')
    else:
        form = SubCategoryForm(instance=subcategory, user=request.user)

    return render(request, 'finance/subcategory_form.html', {
        'form': form,
        'page_title': 'Edit Subcategory',
        'button_text': 'Update Subcategory',
    })


@login_required
def subcategory_delete(request, pk):
    subcategory = get_object_or_404(SubCategory, pk=pk, user=request.user)
    if request.method == 'POST':
        try:
            name = subcategory.name
            subcategory.delete()
            messages.success(request, f'Subcategory "{name}" deleted.')
        except ProtectedError:
            messages.error(
                request,
                f'Cannot delete "{subcategory.name}" because it has existing expense or savings records.',
            )
        return redirect('subcategory_list')

    return render(request, 'finance/subcategory_confirm_delete.html', {
        'subcategory': subcategory,
    })
    
@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user)
    total_income = incomes.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    context = {
        'incomes': incomes,
        'total_income': total_income,
    }
    return render(request, 'finance/income_list.html', context)


@login_required
def income_create(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST, user=request.user)
        if form.is_valid():
            income = form.save(commit=False)
            income.user = request.user
            income.save()
            messages.success(request, f'Income "{income.source}" (₹{income.amount}) added.')
            return redirect('income_list')
    else:
        form = IncomeForm(user=request.user)

    return render(request, 'finance/income_form.html', {
        'form': form,
        'page_title': 'Add Income',
        'button_text': 'Save Income',
    })


@login_required
def income_update(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    if request.method == 'POST':
        form = IncomeForm(request.POST, instance=income, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Income "{income.source}" updated.')
            return redirect('income_list')
    else:
        form = IncomeForm(instance=income, user=request.user)

    return render(request, 'finance/income_form.html', {
        'form': form,
        'page_title': 'Edit Income',
        'button_text': 'Update Income',
    })


@login_required
def income_delete(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    if request.method == 'POST':
        source = income.source
        income.delete()
        messages.success(request, f'Income "{source}" deleted.')
        return redirect('income_list')

    return render(request, 'finance/income_confirm_delete.html', {
        'income': income,
    })