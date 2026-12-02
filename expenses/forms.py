from django import forms
from expenses.models import Category


class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category
        fields = ["name", "category_type"]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter category name"
            }),

            "category_type": forms.Select(attrs={
                "class": "form-control"
            }),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError(
                "Category name cannot be empty."
            )

        return name


from expenses.models import Transaction


class TransactionForm(forms.ModelForm):

    class Meta:
        model = Transaction
        fields = [
            "title",
            "amount",
            "transaction_type",
            "category",
            "date",
            "notes"
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Monthly Salary"
            }),

            "amount": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter amount",
                "step": "0.01",
                "min": "0.01"
            }),

            "transaction_type": forms.Select(attrs={
                "class": "form-control"
            }),

            "category": forms.Select(attrs={
                "class": "form-control"
            }),

            "date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),

            "notes": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Optional notes",
                "rows": 3
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["category"].queryset = (
            Category.objects.filter(user=user)
            if user is not None
            else Category.objects.none()
        )

    def clean(self):
        cleaned_data = super().clean()

        category = cleaned_data.get("category")
        transaction_type = cleaned_data.get("transaction_type")

        if category and transaction_type:
            if category.category_type != transaction_type:
                raise forms.ValidationError(
                    "Category type must match transaction type."
                )

        return cleaned_data

from expenses.models import Budget


class BudgetForm(forms.ModelForm):

    class Meta:
        model = Budget
        fields = ["category", "amount", "month", "year"]

        widgets = {
            "category": forms.Select(attrs={
                "class": "form-control"
            }),

            "amount": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter monthly budget",
                "step": "0.01",
                "min": "0.01"
            }),

            "month": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "1",
                "max": "12"
            }),

            "year": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "2000",
                "max": "9999"
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["category"].queryset = (
            Category.objects.filter(
                user=user,
                category_type=Category.CategoryType.EXPENSE
            )
            if user is not None
            else Category.objects.none()
        )