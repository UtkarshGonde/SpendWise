from expenses.models import Budget, Category


class BudgetService:

    @staticmethod
    def create_budget(user, category_id, amount, month, year):
        category = Category.objects.get(
            id=category_id,
            user=user
        )

        if category.category_type != Category.CategoryType.EXPENSE:
            raise ValueError(
                "Budgets can only be created for expense categories."
            )

        return Budget.objects.create(
            user=user,
            category=category,
            amount=amount,
            month=month,
            year=year
        )

    @staticmethod
    def get_user_budgets(user):
        return Budget.objects.filter(
            user=user
        ).select_related("category").order_by("-year", "-month")

    @staticmethod
    def delete_budget(user, budget_id):
        return Budget.objects.filter(
            user=user,
            id=budget_id
        ).delete()