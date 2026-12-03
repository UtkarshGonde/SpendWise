import calendar
import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from expenses.forms import CategoryForm, TransactionForm, BudgetForm
from expenses.models import Category, Budget, Transaction
from expenses.services import (
    AnalyticsService,
    CategoryService,
    TransactionService,
    BudgetService,
)
from django.views.decorators.http import require_POST


@login_required
def dashboard(request):
    today = timezone.localdate()

    selected_month = request.GET.get("month", today.month)
    selected_year = request.GET.get("year", today.year)

    try:
        selected_month = int(selected_month)
        selected_year = int(selected_year)

        if not 1 <= selected_month <= 12:
            raise ValueError

        if not 2000 <= selected_year <= 9999:
            raise ValueError

    except (ValueError, TypeError):
        selected_month = today.month
        selected_year = today.year

    # Main financial summary
    summary = AnalyticsService.get_dashboard_summary(
        request.user,
        month=selected_month,
        year=selected_year
    )

    # Monthly budget tracking
    budget_tracking = AnalyticsService.get_monthly_budget_tracking(
        user=request.user,
        month=selected_month,
        year=selected_year
    )

    # Expense category breakdown
    category_breakdown = AnalyticsService.get_category_expense_breakdown(
        user=request.user,
        month=selected_month,
        year=selected_year
    )

    # Income category breakdown
    income_breakdown = AnalyticsService.get_income_category_breakdown(
        user=request.user,
        month=selected_month,
        year=selected_year
    )

    # Six-month income and expense trend
    monthly_trend = AnalyticsService.get_monthly_trend(
        user=request.user,
        month=selected_month,
        year=selected_year
    )

    # Latest five transactions
    recent_transactions = AnalyticsService.get_recent_transactions(
        user=request.user,
        limit=5
    )

    # Financial health insights
    financial_insights = AnalyticsService.get_financial_insights(
        summary=summary,
        expense_breakdown=category_breakdown
    )

    context = {
        "summary": summary,
        "budget_tracking": budget_tracking,
        "selected_month": selected_month,
        "selected_year": selected_year,
        "months": [
            (number, calendar.month_name[number])
            for number in range(1, 13)
        ],
        "selected_month_name": calendar.month_name[selected_month],

        # Existing analytics
        "category_breakdown": category_breakdown,

        # New analytics
        "income_breakdown": income_breakdown,
        "monthly_trend": monthly_trend,
        "recent_transactions": recent_transactions,
        "financial_insights": financial_insights,
    }

    return render(
        request,
        "expenses/dashboard.html",
        context
    )


@login_required
def category_list(request):
    categories = CategoryService.get_user_categories(request.user)

    return render(
        request,
        "expenses/category_list.html",
        {"categories": categories}
    )


@login_required
def add_category(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)

        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()

            return redirect("category_list")
    else:
        form = CategoryForm()

    return render(
        request,
        "expenses/category_form.html",
        {"form": form}
    )

@login_required
def transaction_list(request):
    transactions = TransactionService.get_user_transactions(
        request.user
    )

    # Search by transaction title
    search_query = request.GET.get("search", "").strip()

    if search_query:
        transactions = transactions.filter(
            title__icontains=search_query
        )

    # Filter by transaction type
    transaction_type = request.GET.get("type", "")

    if transaction_type in ["INCOME", "EXPENSE"]:
        transactions = transactions.filter(
            transaction_type=transaction_type
        )

    # Filter by category
    selected_category = request.GET.get("category", "")

    if selected_category.isdigit():
        transactions = transactions.filter(
            category_id=int(selected_category)
        )

    # Sorting
    sort_options = {
        "newest": ("-date", "-created_at"),
        "oldest": ("date", "created_at"),
        "highest": ("-amount", "-date"),
        "lowest": ("amount", "-date"),
    }

    selected_sort = request.GET.get("sort", "newest")

    if selected_sort not in sort_options:
        selected_sort = "newest"

    transactions = transactions.order_by(
        *sort_options[selected_sort]
    )

    # Calculate summary for filtered transactions
    transaction_summary = transactions.aggregate(
        total_income=Sum(
            "amount",
            filter=Q(transaction_type="INCOME")
        ),
        total_expenses=Sum(
            "amount",
            filter=Q(transaction_type="EXPENSE")
        )
    )

    total_income = transaction_summary["total_income"] or 0
    total_expenses = transaction_summary["total_expenses"] or 0

    summary = {
        "count": transactions.count(),
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": total_income - total_expenses,
    }

    # CSV Export
    if request.GET.get("export") == "csv":
        response = HttpResponse(
            content_type="text/csv"
        )

        response["Content-Disposition"] = (
            'attachment; filename="spendwise_transactions.csv"'
        )

        writer = csv.writer(response)

        writer.writerow([
            "Title",
            "Amount",
            "Type",
            "Category",
            "Date",
            "Notes",
        ])

        for transaction in transactions.select_related("category"):
            writer.writerow([
                transaction.title,
                transaction.amount,
                transaction.transaction_type,
                transaction.category.name,
                transaction.date.strftime("%d-%m-%Y"),
                transaction.notes,
            ])

        return response

    # Pagination: 10 transactions per page
    paginator = Paginator(transactions, 10)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # Preserve filters in pagination and export links
    query_params = request.GET.copy()
    query_params.pop("page", None)
    query_params.pop("export", None)

    filter_query = query_params.urlencode()

    # User categories
    categories = CategoryService.get_user_categories(
        request.user
    )

    return render(
        request,
        "expenses/transaction_list.html",
        {
            "transactions": page_obj,
            "page_obj": page_obj,
            "search_query": search_query,
            "selected_type": transaction_type,
            "categories": categories,
            "selected_category": selected_category,
            "selected_sort": selected_sort,
            "summary": summary,
            "filter_query": filter_query,
        }
    )
@login_required
def add_transaction(request):
    if request.method == "POST":
        form = TransactionForm(request.POST, user=request.user)

        if form.is_valid():
            data = form.cleaned_data

            TransactionService.create_transaction(
                user=request.user,
                category_id=data["category"].id,
                title=data["title"],
                amount=data["amount"],
                transaction_type=data["transaction_type"],
                date=data["date"],
                notes=data["notes"],
            )

            return redirect("transaction_list")
    else:
        form = TransactionForm(user=request.user)

    return render(
        request,
        "expenses/transaction_form.html",
        {"form": form}
    )

@login_required
def delete_transaction(request, transaction_id):
    if request.method == "POST":
        TransactionService.delete_transaction(
            user=request.user,
            transaction_id=transaction_id
        )

    return redirect("transaction_list")


@login_required
def budget_list(request):
    budgets = BudgetService.get_user_budgets(request.user)

    for budget in budgets:
        budget.month_name = calendar.month_name[budget.month]

    return render(
        request,
        "expenses/budget_list.html",
        {"budgets": budgets}
    )


@login_required
def add_budget(request):
    if request.method == "POST":
        form = BudgetForm(request.POST, user=request.user)

        if form.is_valid():
            data = form.cleaned_data

            BudgetService.create_budget(
                user=request.user,
                category_id=data["category"].id,
                amount=data["amount"],
                month=data["month"],
                year=data["year"],
            )

            return redirect("budget_list")
    else:
        form = BudgetForm(user=request.user)

    return render(
        request,
        "expenses/budget_form.html",
        {"form": form}
    )

@login_required
def edit_transaction(request, transaction_id):
    transaction = get_object_or_404(
        Transaction,
        id=transaction_id,
        user=request.user
    )

    if request.method == "POST":
        form = TransactionForm(
            request.POST,
            user=request.user,
            instance=transaction
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Transaction updated successfully!"
            )
            return redirect("transaction_list")

    else:
        form = TransactionForm(
            user=request.user,
            instance=transaction
        )

    return render(
        request,
        "expenses/edit_transaction.html",
        {"form": form, "transaction": transaction}
    )

@login_required
def edit_budget(request, budget_id):
    budget = get_object_or_404(
        Budget,
        id=budget_id,
        user=request.user
    )

    if request.method == "POST":
        form = BudgetForm(
            request.POST,
            instance=budget,
            user=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Budget updated successfully.")
            return redirect("budget_list")

    else:
        form = BudgetForm(
            instance=budget,
            user=request.user
        )

    return render(
        request,
        "expenses/edit_budget.html",
        {"form": form, "budget": budget}
    )


@login_required
@require_POST
def delete_budget(request, budget_id):
    budget = get_object_or_404(
        Budget,
        id=budget_id,
        user=request.user
    )

    budget.delete()
    messages.success(request, "Budget deleted successfully.")

    return redirect("budget_list")