from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.add_category, name="add_category"),
    path("transactions/", views.transaction_list, name="transaction_list"),
    path("transactions/add/", views.add_transaction, name="add_transaction"),
    path(
    "transactions/<int:transaction_id>/delete/",
    views.delete_transaction,
    name="delete_transaction"
    ),
    path(
    "transactions/<int:transaction_id>/edit/",
    views.edit_transaction,
    name="edit_transaction"
),
    path("budgets/", views.budget_list, name="budget_list"),
    path("budgets/add/", views.add_budget, name="add_budget"),
    path("budgets/<int:budget_id>/edit/", views.edit_budget, name="edit_budget"),
    path("budgets/<int:budget_id>/delete/", views.delete_budget, name="delete_budget"),
]