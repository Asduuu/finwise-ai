"""
Deterministic Financial Calculator Module
------------------------------------------
Performs exact mathematical and rule-based calculations in pure Python.
Completely decoupled from LLM/AI outputs to ensure precision.
"""

from typing import Dict, Any

def calculate_financials(
    monthly_income: float,
    expenses: Dict[str, float],
    savings: float
) -> Dict[str, Any]:
    """
    Computes key financial metrics deterministically.
    Includes zero-income divide-by-zero protection.
    
    Args:
        monthly_income: Gross or net monthly income.
        expenses: Dictionary mapping expense category name to amount.
        savings: Monthly savings amount.
        
    Returns:
        Dictionary containing calculated total expenses, remaining income,
        savings ratio, expense ratio, preliminary heuristic score, and breakdown.
    """
    # 1. Total Expenses
    total_expenses = float(sum(expenses.values())) if expenses else 0.0
    
    # 2. Remaining Income
    remaining_income = monthly_income - total_expenses
    
    # 3 & 4. Savings and Expense Ratios with Divide-by-Zero Protection
    if monthly_income > 0:
        savings_ratio = (savings / monthly_income) * 100.0
        expense_ratio = (total_expenses / monthly_income) * 100.0
        debt_amount = float(expenses.get("loan_debt", 0.0))
        debt_ratio = (debt_amount / monthly_income) * 100.0
    else:
        savings_ratio = 0.0
        expense_ratio = 0.0
        debt_ratio = 0.0

    # 5. Preliminary Weighted Rule-Based Score (0-100)
    score = 0.0
    
    # Savings Component (Max 35 points)
    if savings_ratio >= 20.0:
        score += 35.0
    elif savings_ratio >= 15.0:
        score += 28.0
    elif savings_ratio >= 10.0:
        score += 20.0
    elif savings_ratio >= 5.0:
        score += 12.0
    elif savings_ratio > 0.0:
        score += 5.0

    # Expense Ratio Component (Max 35 points)
    if expense_ratio <= 50.0 and monthly_income > 0:
        score += 35.0
    elif expense_ratio <= 70.0 and monthly_income > 0:
        score += 25.0
    elif expense_ratio <= 85.0 and monthly_income > 0:
        score += 15.0
    elif expense_ratio <= 100.0 and monthly_income > 0:
        score += 5.0
    # Over 100% expense ratio yields 0 pts for expense score

    # Leftover Cash Flow Component (Max 15 points)
    if remaining_income > 500:
        score += 15.0
    elif remaining_income > 0:
        score += 10.0
    elif remaining_income == 0:
        score += 5.0
    # Deficit yields 0 pts

    # Debt Burden Component (Max 15 points)
    if debt_ratio == 0.0:
        score += 15.0
    elif debt_ratio <= 15.0:
        score += 12.0
    elif debt_ratio <= 30.0:
        score += 8.0
    elif debt_ratio <= 50.0:
        score += 4.0
    # High debt (>50%) yields 0 pts

    preliminary_score = min(100.0, max(0.0, score))

    # Categorical breakdown percentages
    category_percentages = {}
    if total_expenses > 0:
        for cat, val in expenses.items():
            category_percentages[cat] = round((val / total_expenses) * 100.0, 1)
    else:
        for cat in expenses:
            category_percentages[cat] = 0.0

    # Find highest expense category
    highest_category = max(expenses, key=expenses.get) if expenses and max(expenses.values()) > 0 else "None"

    return {
        "monthly_income": round(monthly_income, 2),
        "total_expenses": round(total_expenses, 2),
        "remaining_income": round(remaining_income, 2),
        "savings": round(savings, 2),
        "savings_ratio": round(savings_ratio, 2),
        "expense_ratio": round(expense_ratio, 2),
        "debt_ratio": round(debt_ratio, 2),
        "preliminary_score": round(preliminary_score, 1),
        "category_percentages": category_percentages,
        "highest_category": highest_category,
        "is_deficit": remaining_income < 0,
        "is_zero_income": monthly_income <= 0,
    }

def format_expense_breakdown_text(expenses: Dict[str, float], currency_symbol: str = "$") -> str:
    """Formats expense dictionary into clean text string for prompts."""
    lines = []
    total = sum(expenses.values())
    for cat, val in expenses.items():
        clean_name = cat.replace("_", " ").title()
        pct = (val / total * 100.0) if total > 0 else 0.0
        lines.append(f"- {clean_name}: {currency_symbol}{val:,.2f} ({pct:.1f}%)")
    return "\n".join(lines)
