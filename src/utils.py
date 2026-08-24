"""
Utility and Safe JSON Validation Module
----------------------------------------
Implements defensive JSON parsing, schema validation, and UI formatting helpers.
Ensures zero runtime crashes due to malformed LLM responses.
"""

import json
import re
from typing import Dict, Any, Tuple, List

DEFAULT_FALLBACK_JSON = {
    "financial_summary": "Educational Financial Assessment: Profile indicates room for strategic budgeting adjustments to improve overall financial health.",
    "financial_health_score": 60,
    "spending_analysis": [
        {
            "category": "Housing & Rent",
            "observation": "Housing represents a major fixed cost in your monthly budget.",
            "recommendation": "Aim to keep housing costs under 30% of total monthly income."
        },
        {
            "category": "Food & Groceries",
            "observation": "Grocery and dining expenses vary based on lifestyle habits.",
            "recommendation": "Plan meal prep and bulk buying to optimize monthly food expenditure."
        }
    ],
    "risk_level": "MEDIUM",
    "top_priorities": [
        "Establish an emergency fund covering 3-6 months of expenses",
        "Maintain expense ratio under 70% of total income",
        "Automate monthly savings contributions"
    ],
    "budget_recommendations": [
        "Adopt the 50/30/20 budgeting rule (Needs, Wants, Savings)",
        "Track daily discretionary spending",
        "Review recurring subscriptions for potential savings"
    ],
    "savings_strategy": [
        "Direct 15-20% of net income into high-yield savings or investments",
        "Allocate leftover monthly cash flow directly to emergency reserves"
    ],
    "next_month_action_plan": [
        "Review utility and subscription bills",
        "Set up automatic transfer to savings on payday",
        "Log all daily non-essential purchases"
    ]
}

def parse_json_safely(raw_response: str) -> Dict[str, Any]:
    """
    Defensively parses raw LLM output text into a structured JSON dictionary.
    Handles markdown codeblocks, raw JSON text, and missing keys gracefully.
    
    Args:
        raw_response: Raw text returned by ChatOpenAI.
        
    Returns:
        Validated dictionary matching the assignment JSON schema.
    """
    if not raw_response or not isinstance(raw_response, str):
        return DEFAULT_FALLBACK_JSON.copy()
        
    cleaned_text = raw_response.strip()

    # Remove standard markdown code blocks (```json ... ``` or ``` ...)
    cleaned_text = re.sub(r"^```(?:json)?\s*", "", cleaned_text, flags=re.IGNORECASE)
    cleaned_text = re.sub(r"\s*```$", "", cleaned_text)
    cleaned_text = cleaned_text.strip()

    # Extract first JSON object using regex if present
    match = re.search(r"(\{.*\})", cleaned_text, re.DOTALL)
    if match:
        json_str = match.group(1)
    else:
        json_str = cleaned_text

    try:
        data = json.loads(json_str)
        if not isinstance(data, dict):
            return DEFAULT_FALLBACK_JSON.copy()
            
        # Ensure all required keys exist with valid types
        validated_data = {
            "financial_summary": str(data.get("financial_summary", DEFAULT_FALLBACK_JSON["financial_summary"])),
            "financial_health_score": safe_int(data.get("financial_health_score"), 60, min_val=0, max_val=100),
            "spending_analysis": safe_list_dicts(data.get("spending_analysis"), DEFAULT_FALLBACK_JSON["spending_analysis"]),
            "risk_level": validate_risk_level(data.get("risk_level")),
            "top_priorities": safe_list_strings(data.get("top_priorities"), DEFAULT_FALLBACK_JSON["top_priorities"]),
            "budget_recommendations": safe_list_strings(data.get("budget_recommendations"), DEFAULT_FALLBACK_JSON["budget_recommendations"]),
            "savings_strategy": safe_list_strings(data.get("savings_strategy"), DEFAULT_FALLBACK_JSON["savings_strategy"]),
            "next_month_action_plan": safe_list_strings(data.get("next_month_action_plan"), DEFAULT_FALLBACK_JSON["next_month_action_plan"]),
        }
        return validated_data

    except (json.JSONDecodeError, Exception):
        # Fallback dictionary guarantees no UI crash
        fallback = DEFAULT_FALLBACK_JSON.copy()
        fallback["financial_summary"] += " (Note: Structured response formatted with default educational schema)."
        return fallback

def safe_int(val: Any, default: int = 60, min_val: int = 0, max_val: int = 100) -> int:
    """Safely converts value to integer within specified bounds."""
    try:
        num = int(float(val))
        return max(min_val, min(max_val, num))
    except (ValueError, TypeError):
        return default

def validate_risk_level(val: Any) -> str:
    """Validates risk level string against allowed categories."""
    allowed = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
    if isinstance(val, str) and val.upper() in allowed:
        return val.upper()
    return "MEDIUM"

def safe_list_strings(val: Any, default: list) -> list:
    """Ensures value is a non-empty list of strings."""
    if isinstance(val, list) and len(val) > 0:
        return [str(item) for item in val if item]
    return default

def safe_list_dicts(val: Any, default: list) -> list:
    """Ensures spending analysis is a list of formatted dictionaries."""
    if isinstance(val, list) and len(val) > 0:
        result = []
        for item in val:
            if isinstance(item, dict):
                result.append({
                    "category": str(item.get("category", "General Expense")),
                    "observation": str(item.get("observation", "Expense monitored.")),
                    "recommendation": str(item.get("recommendation", "Review category budget.")),
                })
        if result:
            return result
    return default

def get_score_badge(score: float) -> Tuple[str, str, str]:
    """
    Returns score band title, color code, and description.
    Bands:
    80-100: Strong
    60-79: Generally Healthy
    40-59: Needs Improvement
    <40: High Attention
    """
    if score >= 80:
        return "Strong Position", "#10B981", "🟢 Excellent financial health and disciplined savings."
    elif score >= 60:
        return "Generally Healthy", "#3B82F6", "🔵 Stable finances with opportunity for optimization."
    elif score >= 40:
        return "Needs Improvement", "#F59E0B", "🟠 Elevated expense ratio or lower savings reserve."
    else:
        return "High Attention Required", "#EF4444", "🔴 Critical financial strain; urgent budget restructuring recommended."
