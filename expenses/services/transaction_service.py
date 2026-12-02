from expenses.models import Transaction, Category


class TransactionService:

    @staticmethod
    def create_transaction(
        user,
        category_id,
        title,
        amount,
        transaction_type,
        date,
        notes=""
    ):
        category = Category.objects.get(
            id=category_id,
            user=user
        )

        if category.category_type != transaction_type:
            raise ValueError(
                "Transaction type must match category type."
            )

        return Transaction.objects.create(
            user=user,
            category=category,
            title=title,
            amount=amount,
            transaction_type=transaction_type,
            date=date,
            notes=notes
        )

    @staticmethod
    def get_user_transactions(user):
        return Transaction.objects.filter(
            user=user
        ).select_related("category").order_by("-date", "-created_at")

    @staticmethod
    def delete_transaction(user, transaction_id):
        return Transaction.objects.filter(
            user=user,
            id=transaction_id
        ).delete()