"""Tool that exposes the user's monthly budget to the coach agent.

The figures are hard-coded sample data. Swap `_SAMPLE_BUDGET` for a database
or API lookup to make the agent work with real users.
"""

_SAMPLE_BUDGET = {
    "monthly_income": 50_000,
    "spending": {
        "loan_emi": 25_000,
        "essentials": 5_000,
        "entertainment": 5_000,
        "shopping_and_travel": 5_000,
    },
}


def fetch_monthly_budget() -> dict:
    """Returns the user's monthly income, a breakdown of spending by category,
    total spending, and the amount left over to save each month (all in INR).
    """
    spending = dict(_SAMPLE_BUDGET["spending"])
    total_spent = sum(spending.values())
    income = _SAMPLE_BUDGET["monthly_income"]

    return {
        "currency": "INR",
        "monthly_income": income,
        "spending": spending,
        "total_spending": total_spent,
        "monthly_surplus": income - total_spent,
    }
