from expenses.models import Category


class CategoryService:

    @staticmethod
    def create_category(user, name, category_type):
        return Category.objects.create(
            user=user,
            name=name,
            category_type=category_type
        )

    @staticmethod
    def get_user_categories(user):
        return Category.objects.filter(
            user=user
        ).order_by("name")

    @staticmethod
    def delete_category(user, category_id):
        return Category.objects.filter(
            user=user,
            id=category_id
        ).delete()