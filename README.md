from pathlib import Path

readme = r'''<div align="center">

# SpendWise
### Personal Finance Tracker

**Take control of your money. Track income, understand expenses, and plan monthly budgets.**

<p>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white" alt="Python 3.11">
  <img src="https://img.shields.io/badge/Django-Web%20Framework-092E20?logo=django&logoColor=white" alt="Django">
  <img src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Tests-Passing-brightgreen" alt="Tests passing">
  <img src="https://img.shields.io/badge/Currency-INR-orange" alt="INR">
</p>

[Features](#-features) · [Screenshots](#-screenshots) · [Architecture](#-architecture) · [Getting Started](#-getting-started) · [Testing](#-testing)

</div>

---

## 📌 Overview

SpendWise is a personal finance tracking web application built with **Python, Django, and PostgreSQL**. It helps users record income and expenses, organize transactions into categories, create monthly budgets, and understand their financial position through a visual dashboard.

The application starts with an empty transaction history. Financial summaries and charts are populated from records entered by the user rather than pre-filled demo transactions.

**Project goal:** provide a simple, organized place to monitor day-to-day finances and monthly spending.

## ✨ Features

<details open>
<summary><strong>💰 Income and expense management</strong></summary>

- Record both income and expenses.
- Assign each transaction to a matching category.
- Store transaction title, amount, date, and optional notes.
- Edit and delete transactions.
- View recent transactions.
</details>

<details open>
<summary><strong>🏷️ Category management</strong></summary>

- Keep income and expense categories separate.
- Create categories for different types of financial activity.
- Associate transactions with the appropriate category.
- Keep category records scoped to the signed-in user.
</details>

<details open>
<summary><strong>📊 Dashboard and financial analytics</strong></summary>

- Monthly income, expenses, and balance.
- All-time income, expenses, and balance.
- Monthly savings rate and average daily spending.
- Income and expense category breakdowns.
- Six-month income and expense trends.
- Recent transaction summary.
- Financial observations based on recorded activity.
</details>

<details open>
<summary><strong>🎯 Monthly budget tracking</strong></summary>

- Create monthly spending limits by expense category.
- Edit and delete budgets.
- Track spending against a budget.
- View the amount spent, remaining amount, and progress where budget tracking data is available.
- Keep budgets associated with a specific month and year.
</details>

<details open>
<summary><strong>🔎 Transaction discovery and export</strong></summary>

- Search transactions by title.
- Filter by transaction type and category.
- Sort by date or amount.
- Paginate transaction results.
- Export filtered transaction records to CSV.
</details>

<details>
<summary><strong>🔐 Authentication and data access</strong></summary>

- Django authentication.
- Login-protected finance pages.
- User-scoped queries for categories, transactions, and budgets.
- Form validation for transaction and category consistency.
</details>

## 🖥️ Screenshots

Add screenshots of your running application to the repository (for example, in a `screenshots/` folder), then replace the placeholders below with their paths.

| Dashboard | Transactions |
|---|---|
| `<!-- Add: screenshots/dashboard.png -->` | `<!-- Add: screenshots/transactions.png -->` |
| **Categories** | **Monthly Budgets** |
| `<!-- Add: screenshots/categories.png -->` | `<!-- Add: screenshots/budgets.png -->` |

> **Tip:** Use clear screenshots with realistic data that does not expose private financial information.

## 🧰 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | Python 3.11 | Application logic |
| Web framework | Django | Routing, views, forms, authentication, and templates |
| Database | Supabase PostgreSQL | Persistent relational data storage |
| Database connection | `dj-database-url`, `psycopg` | PostgreSQL connection configuration and driver |
| Environment configuration | `python-dotenv` | Load local environment variables |
| Front end | HTML, CSS, JavaScript | Responsive user interface |
| Charts | Chart.js | Dashboard visualizations |
| Testing | Django test framework | Automated application tests |
| Version control | Git and GitHub | Source control |

## 🏗️ Architecture

The application follows a Django-based, layered structure. Views handle web requests, forms validate user input, services contain business operations and analytics, and Django models persist data in PostgreSQL.

```mermaid
flowchart TD
    U[User] --> UI[Browser UI<br/>HTML · CSS · JavaScript]
    UI --> V[Django URLs and Views]
    V --> F[Django Forms and Validation]
    V --> S[Service Layer]
    S --> M[Django Models / ORM]
    M --> DB[(Supabase PostgreSQL)]
    S --> A[Analytics Service]
    A --> V
    V --> UI
```

### Main application areas

```mermaid
flowchart LR
    APP[SpendWise] --> AUTH[Authentication]
    APP --> CAT[Categories]
    APP --> TX[Transactions]
    APP --> BUD[Budgets]
    APP --> DASH[Dashboard]
    TX --> ANALYTICS[Analytics]
    BUD --> ANALYTICS
    CAT --> TX
    ANALYTICS --> DASH
```

## 🗃️ Data Model

The core application data is organized around three main entities:

| Model | Description |
|---|---|
| `Category` | A user-owned income or expense category. Category names are unique per user and category type. |
| `Transaction` | A user-owned income or expense record associated with a category. |
| `Budget` | A monthly spending limit associated with a user's expense category, month, and year. |

### Relationships

```mermaid
erDiagram
    USER ||--o{ CATEGORY : owns
    USER ||--o{ TRANSACTION : records
    USER ||--o{ BUDGET : sets
    CATEGORY ||--o{ TRANSACTION : classifies
    CATEGORY ||--o{ BUDGET : limits

    USER {
        int id
    }
    CATEGORY {
        int id
        string name
        string category_type
        int user_id
    }
    TRANSACTION {
        int id
        string title
        decimal amount
        string transaction_type
        date date
        int user_id
        int category_id
    }
    BUDGET {
        int id
        decimal amount
        int month
        int year
        int user_id
        int category_id
    }
```

## 🚀 Getting Started

Follow these steps to run SpendWise locally on macOS.

### 1. Prerequisites

Make sure you have:

- Python 3.11
- Git
- A Supabase project with a PostgreSQL database
- Terminal access

### 2. Clone the repository

```bash
git clone https://github.com/UtkarshGonde/SpendWise.git
cd SpendWise
```

### 3. Create and activate a virtual environment

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=your_supabase_postgresql_connection_string
```

Use the connection string from your Supabase project. Keep `.env` private: it should not be committed to Git.

> If your local `config/settings.py` requires additional environment variables, configure those according to your settings file. Never put database credentials or Django secret keys in this README.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create an administrator account

```bash
python manage.py createsuperuser
```

Follow the prompts to create your local administrator account.

### 8. Start the development server

```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser and sign in.

## 🧪 Testing

Run the automated Django test suite:

```bash
python manage.py test
```

The test suite covers core service operations, dashboard behavior, transaction listing and filtering, budget listing, and budget form validation.

## 📁 Project Structure

The following is a high-level guide to the main application areas. Your repository may contain additional files and folders.

```text
SpendWise/
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── expenses/
│   ├── migrations/
│   ├── services/
│   │   ├── analytics_service.py
│   │   ├── budget_service.py
│   │   ├── category_service.py
│   │   └── transaction_service.py
│   ├── templates/
│   │   └── expenses/
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── templates/
│   └── registration/
├── .env                 # Local only; do not commit
├── .gitignore
├── manage.py
└── requirements.txt
```

## 💡 Financial calculations

SpendWise presents financial summaries using the records stored in the application.

| Metric | Calculation |
|---|---|
| Balance | Total income − total expenses |
| Monthly balance | Selected-month income − selected-month expenses |
| Savings rate | (Monthly balance ÷ monthly income) × 100 |
| Average daily spending | Selected-month expenses ÷ elapsed days for the current month, or days in the selected past month |
| Category contribution | Category expenses ÷ selected-month expenses × 100 |

When monthly income is zero, the savings-rate calculation is handled without dividing by zero.

## 🔒 Security and privacy notes

- Keep `.env` out of version control.
- Do not commit database URLs, passwords, secret keys, or real personal financial data.
- Use Django's authentication and user-scoped application queries.
- Review database access policies before exposing the database or adding direct client-side/API access.
- Use environment-specific settings and secure deployment configuration before hosting the application publicly.

## 🛣️ Possible future enhancements

These are ideas for future development, not claims about currently implemented functionality:

- Recurring transaction support.
- Downloadable monthly financial reports.
- More advanced date-range analytics.
- Savings goals.
- Improved deployment and production monitoring.

## 👨‍💻 Author

**Utkarsh Gonde**

- GitHub: [@UtkarshGonde](https://github.com/UtkarshGonde)
- Project: [SpendWise](https://github.com/UtkarshGonde/SpendWise)

---

<div align="center">

**Spend smarter. Stay informed. Build better financial habits.**

If you find this project useful, consider giving the repository a ⭐ on GitHub.

</div>
'''

path = Path("/mnt/data/README.md")
path.write_text(readme, encoding="utf-8")
print(f"Created {path} ({len(readme.splitlines())} lines, {path.stat().st_size} bytes)")
