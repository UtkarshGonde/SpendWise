
from decimal import Decimal

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.urls import reverse

from expenses.models import Category, Transaction, Budget
from expenses.services.category_service import CategoryService
from expenses.services.transaction_service import TransactionService
from expenses.services.budget_service import BudgetService
from expenses.services.analytics_service import AnalyticsService
from django.test import TestCase
from django.urls import reverse


User = get_user_model()


class SpendWiseServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpassword123"
        )

        self.income_category = CategoryService.create_category(
            self.user,
            "Salary",
            Category.CategoryType.INCOME
        )

        self.expense_category = CategoryService.create_category(
            self.user,
            "Food",
            Category.CategoryType.EXPENSE
        )

    def test_create_category(self):
        category = CategoryService.create_category(
            self.user,
            "Freelancing",
            Category.CategoryType.INCOME
        )

        self.assertEqual(category.name, "Freelancing")
        self.assertEqual(category.user, self.user)

    def test_get_user_categories(self):
        categories = CategoryService.get_user_categories(self.user)
        self.assertEqual(categories.count(), 2)

    def test_delete_category(self):
        category = CategoryService.create_category(
            self.user,
            "Transport",
            Category.CategoryType.EXPENSE
        )

        CategoryService.delete_category(self.user, category.id)

        self.assertFalse(
            Category.objects.filter(id=category.id).exists()
        )

    def test_create_transaction(self):
        transaction = TransactionService.create_transaction(
            user=self.user,
            category_id=self.expense_category.id,
            title="Lunch",
            amount=Decimal("150.00"),
            transaction_type=Transaction.TransactionType.EXPENSE,
            date=timezone.localdate()
        )

        self.assertEqual(transaction.amount, Decimal("150.00"))
        self.assertEqual(transaction.user, self.user)

    def test_transaction_category_type_mismatch(self):
        with self.assertRaises(ValueError):
            TransactionService.create_transaction(
                user=self.user,
                category_id=self.income_category.id,
                title="Lunch",
                amount=Decimal("150.00"),
                transaction_type=Transaction.TransactionType.EXPENSE,
                date=timezone.localdate()
            )

    def test_user_cannot_access_another_users_category(self):
        with self.assertRaises(Category.DoesNotExist):
            TransactionService.create_transaction(
                user=self.other_user,
                category_id=self.expense_category.id,
                title="Lunch",
                amount=Decimal("150.00"),
                transaction_type=Transaction.TransactionType.EXPENSE,
                date=timezone.localdate()
            )

    def test_create_budget(self):
        budget = BudgetService.create_budget(
            user=self.user,
            category_id=self.expense_category.id,
            amount=Decimal("5000.00"),
            month=12,
            year=2026
        )

        self.assertEqual(budget.amount, Decimal("5000.00"))

    def test_budget_only_for_expense_categories(self):
        with self.assertRaises(ValueError):
            BudgetService.create_budget(
                user=self.user,
                category_id=self.income_category.id,
                amount=Decimal("5000.00"),
                month=12,
                year=2026
            )

    def test_analytics_empty_data(self):
        summary = AnalyticsService.get_dashboard_summary(self.user)

        self.assertEqual(summary["total_income"], Decimal("0.00"))
        self.assertEqual(summary["total_expenses"], Decimal("0.00"))
        self.assertEqual(summary["balance"], Decimal("0.00"))

    def test_analytics_with_transactions(self):
        TransactionService.create_transaction(
            user=self.user,
            category_id=self.income_category.id,
            title="Salary",
            amount=Decimal("30000.00"),
            transaction_type=Transaction.TransactionType.INCOME,
            date=timezone.localdate()
        )

        TransactionService.create_transaction(
            user=self.user,
            category_id=self.expense_category.id,
            title="Groceries",
            amount=Decimal("5000.00"),
            transaction_type=Transaction.TransactionType.EXPENSE,
            date=timezone.localdate()
        )

        summary = AnalyticsService.get_dashboard_summary(self.user)

        self.assertEqual(summary["total_income"], Decimal("30000.00"))
        self.assertEqual(summary["total_expenses"], Decimal("5000.00"))
        self.assertEqual(summary["balance"], Decimal("25000.00"))


class SpendWiseDashboardTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="dashboarduser",
            password="testpassword123"
        )

        self.client.login(
            username="dashboarduser",
            password="testpassword123"
        )

    def test_dashboard_loads_successfully(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_uses_correct_template(self):
        response = self.client.get(reverse("dashboard"))

        self.assertTemplateUsed(
            response,
            "expenses/dashboard.html"
        )

    def test_dashboard_contains_required_context(self):
        response = self.client.get(reverse("dashboard"))

        self.assertIn("summary", response.context)
        self.assertIn("budget_tracking", response.context)
        self.assertIn("category_breakdown", response.context)
        self.assertIn("income_breakdown", response.context)
        self.assertIn("monthly_trend", response.context)
        self.assertIn("recent_transactions", response.context)
        self.assertIn("financial_insights", response.context)

    def test_dashboard_month_year_filter(self):
        response = self.client.get(
            reverse("dashboard"),
            {"month": 5, "year": 2026}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_month"], 5)
        self.assertEqual(response.context["selected_year"], 2026)

    def test_dashboard_invalid_filter_uses_current_month(self):
        today = timezone.localdate()

        response = self.client.get(
            reverse("dashboard"),
            {"month": 15, "year": 2026}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_month"], today.month)
        self.assertEqual(response.context["selected_year"], today.year)

    def test_dashboard_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)


class SpendWiseTransactionListTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="transactionuser",
            password="testpassword123"
        )

        self.other_user = User.objects.create_user(
            username="othertransactionuser",
            password="testpassword123"
        )

        self.client.login(
            username="transactionuser",
            password="testpassword123"
        )

        self.income_category = CategoryService.create_category(
            self.user,
            "Salary",
            Category.CategoryType.INCOME
        )

        self.expense_category = CategoryService.create_category(
            self.user,
            "Food",
            Category.CategoryType.EXPENSE
        )

        TransactionService.create_transaction(
            user=self.user,
            category_id=self.income_category.id,
            title="Monthly Salary",
            amount=Decimal("30000.00"),
            transaction_type=Transaction.TransactionType.INCOME,
            date=timezone.localdate()
        )

        TransactionService.create_transaction(
            user=self.user,
            category_id=self.expense_category.id,
            title="Grocery Shopping",
            amount=Decimal("2000.00"),
            transaction_type=Transaction.TransactionType.EXPENSE,
            date=timezone.localdate()
        )

    def test_transaction_list_loads(self):
        response = self.client.get(reverse("transaction_list"))
        self.assertEqual(response.status_code, 200)

    def test_transaction_search(self):
        response = self.client.get(
            reverse("transaction_list"),
            {"search": "Salary"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["transactions"]), 1)
        self.assertEqual(
            response.context["transactions"][0].title,
            "Monthly Salary"
        )

    def test_transaction_type_filter(self):
        response = self.client.get(
            reverse("transaction_list"),
            {"type": "EXPENSE"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["transactions"]), 1)
        self.assertEqual(
            response.context["transactions"][0].transaction_type,
            "EXPENSE"
        )

    def test_transaction_category_filter(self):
        response = self.client.get(
            reverse("transaction_list"),
            {"category": self.expense_category.id}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["transactions"]), 1)

    def test_transaction_sorting_highest_first(self):
        response = self.client.get(
            reverse("transaction_list"),
            {"sort": "highest"}
        )

        self.assertEqual(response.status_code, 200)

        transactions = response.context["transactions"]

        self.assertEqual(
            transactions[0].title,
            "Monthly Salary"
        )

    def test_transaction_summary(self):
        response = self.client.get(reverse("transaction_list"))

        summary = response.context["summary"]

        self.assertEqual(summary["count"], 2)
        self.assertEqual(summary["total_income"], Decimal("30000.00"))
        self.assertEqual(summary["total_expenses"], Decimal("2000.00"))
        self.assertEqual(summary["balance"], Decimal("28000.00"))

    def test_transaction_csv_export(self):
        response = self.client.get(
            reverse("transaction_list"),
            {"export": "csv"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv")
        self.assertIn(
            "attachment; filename=",
            response["Content-Disposition"]
        )

        content = response.content.decode("utf-8")

        self.assertIn("Monthly Salary", content)
        self.assertIn("Grocery Shopping", content)

    def test_transaction_list_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("transaction_list"))
        self.assertEqual(response.status_code, 302)

    def test_user_cannot_see_other_users_transactions(self):
        other_category = CategoryService.create_category(
            self.other_user,
            "Other Food",
            Category.CategoryType.EXPENSE
        )

        TransactionService.create_transaction(
            user=self.other_user,
            category_id=other_category.id,
            title="Private Transaction",
            amount=Decimal("9000.00"),
            transaction_type=Transaction.TransactionType.EXPENSE,
            date=timezone.localdate()
        )

        response = self.client.get(reverse("transaction_list"))

        self.assertEqual(response.status_code, 200)

        transaction_titles = [
            transaction.title
            for transaction in response.context["transactions"]
        ]

        self.assertNotIn("Private Transaction", transaction_titles)


class SpendWiseBudgetListTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="budgetuser",
            password="testpassword123"
        )

        self.other_user = User.objects.create_user(
            username="otherbudgetuser",
            password="testpassword123"
        )

        self.client.login(
            username="budgetuser",
            password="testpassword123"
        )

        self.expense_category = CategoryService.create_category(
            self.user,
            "Food",
            Category.CategoryType.EXPENSE
        )

    def test_budget_list_loads(self):
        response = self.client.get(reverse("budget_list"))

        self.assertEqual(response.status_code, 200)

    def test_budget_list_uses_correct_template(self):
        response = self.client.get(reverse("budget_list"))

        self.assertTemplateUsed(
            response,
            "expenses/budget_list.html"
        )

    def test_budget_list_contains_budgets(self):
        budget = BudgetService.create_budget(
            user=self.user,
            category_id=self.expense_category.id,
            amount=Decimal("5000.00"),
            month=12,
            year=2026
        )

        response = self.client.get(reverse("budget_list"))

        self.assertEqual(response.status_code, 200)
        self.assertIn(budget, response.context["budgets"])

    def test_budget_list_only_shows_current_users_budgets(self):
        other_category = CategoryService.create_category(
            self.other_user,
            "Other Food",
            Category.CategoryType.EXPENSE
        )

        other_budget = BudgetService.create_budget(
            user=self.other_user,
            category_id=other_category.id,
            amount=Decimal("8000.00"),
            month=12,
            year=2026
        )

        response = self.client.get(reverse("budget_list"))

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(other_budget, response.context["budgets"])

    def test_budget_list_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("budget_list"))

        self.assertEqual(response.status_code, 302)



class SpendWiseBudgetFormTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="budgetformuser",
            password="testpassword123"
        )

        self.other_user = User.objects.create_user(
            username="otherbudgetformuser",
            password="testpassword123"
        )

        self.client.login(
            username="budgetformuser",
            password="testpassword123"
        )

        self.expense_category = CategoryService.create_category(
            self.user,
            "Food",
            Category.CategoryType.EXPENSE
        )

        self.income_category = CategoryService.create_category(
            self.user,
            "Salary",
            Category.CategoryType.INCOME
        )

    def test_add_budget_page_loads(self):
        response = self.client.get(reverse("add_budget"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "expenses/budget_form.html"
        )

    def test_create_budget_with_valid_data(self):
        response = self.client.post(
            reverse("add_budget"),
            {
                "category": self.expense_category.id,
                "amount": "5000.00",
                "month": 12,
                "year": 2026,
            }
        )

        self.assertRedirects(
            response,
            reverse("budget_list")
        )

        self.assertTrue(
            Budget.objects.filter(
                user=self.user,
                category=self.expense_category,
                amount=Decimal("5000.00"),
                month=12,
                year=2026
            ).exists()
        )

    def test_income_category_not_available_in_budget_form(self):
        response = self.client.get(reverse("add_budget"))

        form = response.context["form"]

        available_categories = list(
            form.fields["category"].queryset
        )

        self.assertIn(
            self.expense_category,
            available_categories
        )

        self.assertNotIn(
            self.income_category,
            available_categories
        )

    def test_user_cannot_create_budget_for_another_users_category(self):
        other_category = CategoryService.create_category(
            self.other_user,
            "Other Food",
            Category.CategoryType.EXPENSE
        )

        response = self.client.post(
            reverse("add_budget"),
            {
                "category": other_category.id,
                "amount": "5000.00",
                "month": 12,
                "year": 2026,
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            Budget.objects.filter(user=self.user).exists()
        )

    def test_invalid_budget_amount(self):
        response = self.client.post(
            reverse("add_budget"),
            {
                "category": self.expense_category.id,
                "amount": "0",
                "month": 12,
                "year": 2026,
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            Budget.objects.filter(user=self.user).exists()
        )

    def test_add_budget_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("add_budget"))

        self.assertEqual(response.status_code, 302)
