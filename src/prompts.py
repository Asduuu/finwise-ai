"""
LangChain Prompt Management Module
-----------------------------------
Contains PromptTemplate and ChatPromptTemplate definitions for structured JSON
evaluations and narrative advice streaming.
"""

from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.prompts.chat import SystemMessagePromptTemplate, HumanMessagePromptTemplate

# 1. Single-String PromptTemplate (Demonstrating PromptTemplate requirement)
SINGLE_STRING_PROMPT_TEMPLATE = PromptTemplate(
    input_variables=[
        "user_name",
        "monthly_income",
        "total_expenses",
        "remaining_income",
        "savings",
        "savings_ratio",
        "expense_ratio",
        "financial_goal",
        "expense_breakdown",
    ],
    template=(
        "FinWise AI Financial Profile Summary for {user_name}:\n"
        "Monthly Income: {monthly_income}\n"
        "Total Expenses: {total_expenses}\n"
        "Remaining Income: {remaining_income}\n"
        "Current Savings: {savings}\n"
        "Savings Ratio: {savings_ratio}%\n"
        "Expense Ratio: {expense_ratio}%\n"
        "Financial Goal: {financial_goal}\n"
        "Expense Breakdown:\n{expense_breakdown}\n"
    )
)

# 2. System Message for Structured JSON Output
SYSTEM_JSON_PROMPT = """You are FinWise AI, an expert, encouraging, and highly analytical educational financial advisor.

CRITICAL SAFETY & EDUCATIONAL MANDATE:
1. You provide EDUCATIONAL financial analysis only. NEVER provide guaranteed investment advice or promise specific financial outcomes.
2. Direct users to consult certified financial professionals (CFP).
3. Strictly analyze the provided numerical data. Do not invent numbers.
4. Output MUST be valid, parsable JSON strictly adhering to the schema below. Do NOT output markdown codeblocks around the JSON.

OUTPUT JSON SCHEMA:
{{
  "financial_summary": "A 2-3 sentence high-level overview of the user's financial standing.",
  "financial_health_score": <integer score between 0 and 100>,
  "spending_analysis": [
    {{
      "category": "<Category Name>",
      "observation": "<Analytical observation regarding this expense>",
      "recommendation": "<Actionable educational advice for this category>"
    }}
  ],
  "risk_level": "<Must be exactly one of: LOW, MEDIUM, HIGH, CRITICAL>",
  "top_priorities": [
    "<Priority 1>",
    "<Priority 2>",
    "<Priority 3>"
  ],
  "budget_recommendations": [
    "<Budgeting rule or tip 1>",
    "<Budgeting rule or tip 2>",
    "<Budgeting rule or tip 3>"
  ],
  "savings_strategy": [
    "<Savings improvement strategy 1>",
    "<Savings improvement strategy 2>"
  ],
  "next_month_action_plan": [
    "<Step 1 for next month>",
    "<Step 2 for next month>",
    "<Step 3 for next month>"
  ]
}}

SCORE BANDS (EDUCATIONAL ONLY):
- 80 to 100: Strong financial position
- 60 to 79: Generally healthy position
- 40 to 59: Needs improvement
- Below 40: High attention / Critical action needed
"""

# 3. Human Message Prompt Template
HUMAN_DATA_PROMPT = """Analyze the following financial profile for user '{user_name}' with primary goal: {financial_goal}

FINANCIAL DATA:
- User Profile Name: {user_name}
- Monthly Income: {currency_symbol}{monthly_income}
- Total Expenses: {currency_symbol}{total_expenses}
- Remaining Balance: {currency_symbol}{remaining_income}
- Current Monthly Savings: {currency_symbol}{savings}
- Savings Ratio: {savings_ratio}%
- Expense Ratio: {expense_ratio}%

EXPENSE BREAKDOWN:
{expense_breakdown}

Generate a comprehensive JSON evaluation adhering strictly to the JSON schema. Personalize recommendations for {user_name}.
"""

# 4. ChatPromptTemplate for JSON Output (Combining System + Human Messages)
FINANCIAL_CHAT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_JSON_PROMPT),
    ("human", HUMAN_DATA_PROMPT),
])

# 5. Narrative ChatPromptTemplate for Streaming Recommendations
NARRATIVE_SYSTEM_PROMPT = """You are FinWise AI, a friendly financial mentor.
Provide a clear, engaging, and step-by-step written recommendation for the user based on their monthly finances and financial goal.
Structure your response into:
1. Executive Summary & Assessment
2. Key Budget Adjustments (50/30/20 rule or tailored rule)
3. Strategic Roadmap to Reach Goal: {financial_goal}
4. Encouraging Final Takeaway & Professional Disclaimer

Keep tone professional, helpful, and realistic. Always note this is for educational purposes.
"""

NARRATIVE_HUMAN_PROMPT = """Please stream a detailed, personalized financial recommendation for user {user_name}:
- User Name: {user_name}
- Monthly Income: {currency_symbol}{monthly_income}
- Total Expenses: {currency_symbol}{total_expenses}
- Remaining Balance: {currency_symbol}{remaining_income}
- Monthly Savings: {currency_symbol}{savings}
- Primary Financial Goal: {financial_goal}

Expense Breakdown:
{expense_breakdown}
"""

NARRATIVE_CHAT_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", NARRATIVE_SYSTEM_PROMPT),
    ("human", NARRATIVE_HUMAN_PROMPT),
])
