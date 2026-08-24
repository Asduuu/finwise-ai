"""
Configuration Module for FinWise AI
------------------------------------
Handles environment variable loading, application settings, form choices,
and educational disclaimer constants.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Credentials & Defaults
DEFAULT_OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DEFAULT_MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-4o-mini")
DEFAULT_TEMPERATURE = float(os.getenv("DEFAULT_TEMPERATURE", "0.3"))

AVAILABLE_MODELS = [
    "gpt-4o-mini",
    "gpt-4o",
    "gpt-3.5-turbo",
]

# Educational Disclaimer Constants
EDUCATIONAL_DISCLAIMER_SHORT = (
    "⚠️ **Educational Use Only:** FinWise AI is a learning prototype. "
    "It does not provide professional financial, tax, or investment advice."
)

EDUCATIONAL_DISCLAIMER_FULL = (
    "**IMPORTANT EDUCATIONAL DISCLAIMER**\n\n"
    "The financial analysis, budget calculations, and AI recommendations provided by FinWise AI "
    "are strictly for educational and informational purposes. This application does not provide "
    "guaranteed financial or investment advice, execute financial transactions, connect to bank accounts, "
    "or guarantee any financial outcome. Users should consult a certified financial planner (CFP) "
    "or qualified advisor before making financial decisions."
)

# Currency Options
CURRENCIES = {
    "USD ($)": "$",
    "EUR (€)": "€",
    "GBP (£)": "£",
    "PKR (₨)": "₨",
    "INR (₹)": "₹",
    "CAD ($)": "CA$",
    "AUD ($)": "A$",
}

# Financial Goals
FINANCIAL_GOALS = [
    "Save Money",
    "Emergency Fund",
    "Pay Off Debt",
    "Vacation / Major Purchase",
    "Start a Business",
    "Improve Monthly Budgeting",
]

# 10 Expense Categories required by Assignment
EXPENSE_CATEGORIES = [
    ("housing", "Housing & Rent", 1200.0),
    ("food", "Food & Groceries", 500.0),
    ("transportation", "Transportation", 300.0),
    ("utilities", "Utilities & Bills", 200.0),
    ("education", "Education & Courses", 150.0),
    ("healthcare", "Healthcare & Medical", 150.0),
    ("entertainment", "Entertainment & Leisure", 200.0),
    ("loan_debt", "Loan & Debt Payments", 400.0),
    ("savings_investments", "Extra Investments / Savings", 300.0),
    ("other", "Other Miscellaneous", 100.0),
]

# Cache Options
CACHE_OPTIONS = [
    "InMemoryCache",
    "SQLiteCache",
    "Disabled",
]

SQLITE_CACHE_DB = ".langchain_cache.db"
