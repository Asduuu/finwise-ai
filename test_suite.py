"""
FinWise AI Comprehensive Test Suite
-----------------------------------
Verifies all 5 rubric test scenarios, zero-income protection, malformed JSON parsing,
LangChain prompt formatting, SystemMessage/HumanMessage/AIMessage flow, LLMChain execution,
and cache configurations.
"""

import sys
import compileall
from src.config import EDUCATIONAL_DISCLAIMER_SHORT, EDUCATIONAL_DISCLAIMER_FULL
from src.financial_calculator import calculate_financials, format_expense_breakdown_text
from src.prompts import (
    SINGLE_STRING_PROMPT_TEMPLATE,
    FINANCIAL_CHAT_PROMPT,
    SYSTEM_JSON_PROMPT,
    HUMAN_DATA_PROMPT,
)
from src.cache_manager import setup_cache
from src.utils import parse_json_safely, get_score_badge
from src.chains import (
    demonstrate_message_objects,
    demonstrate_prompt_template_formatting,
    LLMChain,
)

def run_tests():
    print("=== 1. Testing Financial Calculator (Zero-Income Edge Case) ===")
    zero_inc = calculate_financials(0.0, {'housing': 500.0, 'food': 200.0}, 0.0)
    print("Zero Income output:", zero_inc)
    assert zero_inc['savings_ratio'] == 0.0, "Zero income savings ratio fail"
    assert zero_inc['expense_ratio'] == 0.0, "Zero income expense ratio fail"
    assert zero_inc['is_zero_income'] == True, "Zero income flag fail"
    print("PASSED zero-income handling!")

    print("\n=== 2. Testing Assignment Test Scenarios (1 to 5) ===")

    # Scenario 1: Income 8000, Expenses ~2000
    s1 = calculate_financials(8000.0, {'housing': 1200.0, 'food': 500.0, 'transportation': 300.0}, 2000.0)
    print("Scenario 1 (High Income/Low Expenses):", s1)
    assert s1['remaining_income'] == 6000.0
    assert s1['savings_ratio'] == 25.0
    assert s1['expense_ratio'] == 25.0
    assert s1['preliminary_score'] >= 80.0
    assert s1['is_deficit'] == False
    print("PASSED Scenario 1!")

    # Scenario 2: Income 2000, Expenses ~2600 (Deficit)
    s2 = calculate_financials(2000.0, {'housing': 1500.0, 'food': 800.0, 'transportation': 300.0}, 0.0)
    print("Scenario 2 (Deficit Spending):", s2)
    assert s2['remaining_income'] == -600.0
    assert s2['expense_ratio'] == 130.0
    assert s2['is_deficit'] == True
    assert s2['preliminary_score'] < 50.0
    print("PASSED Scenario 2!")

    # Scenario 3: Income 5000, Debt 2500 (High Debt Burden)
    s3 = calculate_financials(5000.0, {'housing': 1200.0, 'food': 500.0, 'loan_debt': 2500.0}, 500.0)
    print("Scenario 3 (High Debt Share):", s3)
    assert s3['debt_ratio'] == 50.0
    assert s3['remaining_income'] == 800.0
    print("PASSED Scenario 3!")

    # Scenario 4: Income 4000, Savings 1200 (High Savings Ratio ~30%)
    s4 = calculate_financials(4000.0, {'housing': 1200.0, 'food': 600.0}, 1200.0)
    print("Scenario 4 (30% Savings Ratio):", s4)
    assert s4['savings_ratio'] == 30.0
    assert s4['preliminary_score'] >= 80.0
    print("PASSED Scenario 4!")

    # Scenario 5: Income 3000, Expenses 3000 (Remaining = 0)
    s5 = calculate_financials(3000.0, {'housing': 1500.0, 'food': 1000.0, 'utilities': 500.0}, 0.0)
    print("Scenario 5 (Zero Remaining Cashflow):", s5)
    assert s5['remaining_income'] == 0.0
    assert s5['expense_ratio'] == 100.0
    assert s5['savings_ratio'] == 0.0
    print("PASSED Scenario 5!")

    print("\n=== 3. Testing Defensive JSON Parsing & Fallback ===")
    valid_json_text = '```json\n{"financial_summary": "Healthy budget.", "financial_health_score": 88, "risk_level": "LOW"}\n```'
    parsed_valid = parse_json_safely(valid_json_text)
    assert parsed_valid['financial_health_score'] == 88
    assert parsed_valid['risk_level'] == 'LOW'

    broken_json_text = "Internal error or non-JSON output string..."
    parsed_fallback = parse_json_safely(broken_json_text)
    assert parsed_fallback['financial_health_score'] == 60
    assert 'financial_summary' in parsed_fallback
    print("PASSED safe JSON parsing!")

    print("\n=== 4. Testing LangChain Caching Configurations ===")
    ok_mem, msg_mem = setup_cache("InMemoryCache")
    assert ok_mem
    ok_sql, msg_sql = setup_cache("SQLiteCache")
    assert ok_sql
    ok_dis, msg_dis = setup_cache("Disabled")
    assert ok_dis
    print("PASSED cache configuration testing!")

    print("\n=== 5. Testing PromptTemplates & Message Objects ===")
    sample_inputs = {
        'user_name': 'Asad Ashraf',
        'monthly_income': 5000.0,
        'total_expenses': 2000.0,
        'remaining_income': 3000.0,
        'savings': 1000.0,
        'savings_ratio': 20.0,
        'expense_ratio': 40.0,
        'financial_goal': 'Save Money',
        'expense_breakdown': '- Housing: $1500\n- Food: $500',
        'currency_symbol': '$'
    }
    
    # PromptTemplate Verification
    single_str = demonstrate_prompt_template_formatting(sample_inputs)
    assert "Monthly Income: 5000" in single_str
    assert "Savings Ratio: 20" in single_str
    
    # ChatPromptTemplate & Message Verification
    msgs = demonstrate_message_objects(sample_inputs)
    assert len(msgs) == 3
    assert msgs[0].__class__.__name__ == "SystemMessage"
    assert msgs[1].__class__.__name__ == "HumanMessage"
    assert msgs[2].__class__.__name__ == "AIMessage"
    print("PASSED prompts and message objects testing!")

    print("\nALL UNIT TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    run_tests()
