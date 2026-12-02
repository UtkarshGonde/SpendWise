
import calendar
from datetime import date
from decimal import Decimal

from django.db.models import Sum, Q
from django.utils import timezone

from expenses.models import Transaction


class AnalyticsService:

    @staticmethod
    def get_dashboard_summary(user, month=None, year=None):
        today = timezone.localdate()

        if month is None or year is None:
            month = today.month
            year = today.year

        transactions = Transaction.objects.filter(user=user)

        # All-time totals
        totals = transactions.aggregate(
            total_income=Sum(
                "amount",
                filter=Q(transaction_type="INCOME")
            ),
            total_expenses=Sum(
                "amount",
                filter=Q(transaction_type="EXPENSE")
            )
        )

        total_income = totals["total_income"] or Decimal("0.00")
        total_expenses = totals["total_expenses"] or Decimal("0.00")

        # Selected month totals
        monthly_transactions = transactions.filter(
            date__year=year,
            date__month=month
        )

        monthly_totals = monthly_transactions.aggregate(
            monthly_income=Sum(
                "amount",
                filter=Q(transaction_type="INCOME")
            ),
            monthly_expenses=Sum(
                "amount",
                filter=Q(transaction_type="EXPENSE")
            )
        )

        monthly_income = (
            monthly_totals["monthly_income"] or Decimal("0.00")
        )

        monthly_expenses = (
            monthly_totals["monthly_expenses"] or Decimal("0.00")
        )

        monthly_balance = monthly_income - monthly_expenses

        monthly_savings_rate = (
            (monthly_balance / monthly_income) * Decimal("100")
            if monthly_income > 0
            else Decimal("0.00")
        ).quantize(Decimal("0.01"))

        # Average daily spending
        days_in_month = calendar.monthrange(year, month)[1]

        if year == today.year and month == today.month:
            days_counted = today.day
        else:
            days_counted = days_in_month

        average_daily_expenses = (
            monthly_expenses / Decimal(days_counted)
            if days_counted > 0
            else Decimal("0.00")
        ).quantize(Decimal("0.01"))

        return {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": total_income - total_expenses,
            "monthly_income": monthly_income,
            "monthly_expenses": monthly_expenses,
            "monthly_balance": monthly_balance,
            "monthly_savings_rate": monthly_savings_rate,
            "average_daily_expenses": average_daily_expenses,
        }

    @staticmethod
    def get_monthly_budget_tracking(user, month, year):

        from expenses.models import Budget

        budgets = Budget.objects.filter(
            user=user,
            month=month,
            year=year
        ).select_related("category")

        tracking_data = []

        for budget in budgets:

            actual_expenses = Transaction.objects.filter(
                user=user,
                category=budget.category,
                transaction_type="EXPENSE",
                date__month=month,
                date__year=year
            ).aggregate(
                total=Sum("amount")
            )["total"] or Decimal("0.00")

            remaining = budget.amount - actual_expenses

            percentage_used = (
                (actual_expenses / budget.amount) * 100
                if budget.amount > 0
                else Decimal("0.00")
            )

            tracking_data.append({
                "category": budget.category.name,
                "budget_amount": budget.amount,
                "actual_expenses": actual_expenses,
                "remaining": remaining,
                "percentage_used": round(percentage_used, 2),
            })

        return tracking_data

    @staticmethod
    def get_category_expense_breakdown(user, month, year):

        expenses = Transaction.objects.filter(
            user=user,
            transaction_type="EXPENSE",
            date__month=month,
            date__year=year
        )

        breakdown = list(
            expenses.values("category__name")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )

        grand_total = sum(
            (item["total"] for item in breakdown),
            Decimal("0.00")
        )

        return [
            {
                "category": item["category__name"],
                "total": item["total"],
                "percentage": (
                    (item["total"] / grand_total) * Decimal("100")
                ).quantize(Decimal("0.01"))
                if grand_total > 0 else Decimal("0.00"),
            }
            for item in breakdown
        ]

    @staticmethod
    def get_income_category_breakdown(user, month, year):

        income = Transaction.objects.filter(
            user=user,
            transaction_type="INCOME",
            date__month=month,
            date__year=year
        )

        breakdown = list(
            income.values("category__name")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )

        grand_total = sum(
            (item["total"] for item in breakdown),
            Decimal("0.00")
        )

        return [
            {
                "category": item["category__name"],
                "total": item["total"],
                "percentage": (
                    (item["total"] / grand_total) * Decimal("100")
                ).quantize(Decimal("0.01"))
                if grand_total > 0 else Decimal("0.00"),
            }
            for item in breakdown
        ]

    @staticmethod
    def get_monthly_trend(user, month, year):

        # Six months ending with the selected month
        selected_index = year * 12 + month - 1
        trend = []

        for offset in range(5, -1, -1):
            month_index = selected_index - offset
            trend_year = month_index // 12
            trend_month = month_index % 12 + 1

            monthly_transactions = Transaction.objects.filter(
                user=user,
                date__year=trend_year,
                date__month=trend_month
            )

            totals = monthly_transactions.aggregate(
                income=Sum(
                    "amount",
                    filter=Q(transaction_type="INCOME")
                ),
                expenses=Sum(
                    "amount",
                    filter=Q(transaction_type="EXPENSE")
                )
            )

            trend.append({
                "month": (
                    f"{calendar.month_abbr[trend_month]} {trend_year}"
                ),
                "income": totals["income"] or Decimal("0.00"),
                "expenses": totals["expenses"] or Decimal("0.00"),
            })

        return trend

    @staticmethod
    def get_recent_transactions(user, limit=5):

        return Transaction.objects.filter(
            user=user
        ).select_related(
            "category"
        ).order_by(
            "-date", "-created_at"
        )[:limit]

    @staticmethod
    def get_financial_insights(summary, expense_breakdown):

        insights = []

        monthly_income = summary["monthly_income"]
        monthly_expenses = summary["monthly_expenses"]
        monthly_balance = summary["monthly_balance"]
        savings_rate = summary["monthly_savings_rate"]

        if monthly_income == 0 and monthly_expenses == 0:
            insights.append(
                "No transactions recorded for this month yet. "
                "Add transactions to start seeing your financial insights."
            )

        elif monthly_income == 0:
            insights.append(
                "You have recorded expenses but no income this month. "
                "Review your spending and add any missing income."
            )

        elif monthly_balance < 0:
            insights.append(
                "Your expenses are higher than your income this month. "
                "Consider reviewing your spending."
            )

        elif savings_rate >= 20:
            insights.append(
                "Great work! You are saving at least 20% of your income "
                "this month."
            )

        else:
            insights.append(
                "Your income is currently higher than your expenses. "
                "Look for opportunities to increase your savings."
            )

        if expense_breakdown:
            highest_category = expense_breakdown[0]

            insights.append(
                f"Your highest spending category is "
                f"{highest_category['category']}, accounting for "
                f"{highest_category['percentage']}% of your expenses."
            )

        return insights
