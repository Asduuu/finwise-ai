"""
FinWise AI — Streamlit Main Application Interface
--------------------------------------------------
Interactive Web Application for AI-Powered Personal Financial Analysis,
Deterministic Calculations, Prompt Orchestration, Caching, and Streaming.
"""

import streamlit as st
import pandas as pd

try:
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    px = None
    HAS_PLOTLY = False

# Internal Module Imports
from src.config import (
    DEFAULT_OPENAI_API_KEY,
    DEFAULT_MODEL_NAME,
    DEFAULT_TEMPERATURE,
    AVAILABLE_MODELS,
    CURRENCIES,
    FINANCIAL_GOALS,
    EXPENSE_CATEGORIES,
    CACHE_OPTIONS,
    EDUCATIONAL_DISCLAIMER_SHORT,
    EDUCATIONAL_DISCLAIMER_FULL,
)
from src.financial_calculator import (
    calculate_financials,
    format_expense_breakdown_text,
)
from src.cache_manager import setup_cache
from src.chains import (
    get_llm,
    execute_financial_analysis_chain,
    stream_financial_recommendations,
    demonstrate_message_objects,
    demonstrate_prompt_template_formatting,
)
from src.utils import get_score_badge, DEFAULT_FALLBACK_JSON

# ----------------------------- PAGE CONFIG -----------------------------
st.set_page_config(
    page_title="FinWise AI - Financial Assistant",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- CUSTOM CSS STYLING -----------------------------
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0E1117;
        color: #E2E8F0;
    }
    .metric-card {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
    }
    .disclaimer-box {
        background-color: #451A03;
        border-left: 4px solid #F59E0B;
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 20px;
        color: #FDE68A;
    }
    .risk-badge-low {
        background-color: #065F46; color: #34D399; font-weight: bold; padding: 4px 12px; border-radius: 9999px;
    }
    .risk-badge-medium {
        background-color: #92400E; color: #FBBF24; font-weight: bold; padding: 4px 12px; border-radius: 9999px;
    }
    .risk-badge-high {
        background-color: #991B1B; color: #FCA5A5; font-weight: bold; padding: 4px 12px; border-radius: 9999px;
    }
    .risk-badge-critical {
        background-color: #7F1D1D; color: #FECACA; font-weight: bold; padding: 4px 12px; border-radius: 9999px; animate: pulse 2s infinite;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------- SIDEBAR -----------------------------
st.sidebar.title("💰 FinWise AI")
st.sidebar.caption("LangChain-Powered Personal Budget Assistant")
st.sidebar.markdown("---")

# Educational Disclaimer in Sidebar
st.sidebar.warning("⚠️ **Educational Use Only**\nNot certified financial advice. For information purposes only.")

# API Key & Model Configuration
st.sidebar.subheader("⚙️ Model Configuration")
api_key = st.sidebar.text_input(
    "OpenAI API Key",
    value=DEFAULT_OPENAI_API_KEY,
    type="password",
    help="Enter your OpenAI API Key (sk-...). Can also be set in .env file.",
)

model_name = st.sidebar.selectbox(
    "OpenAI Model",
    options=AVAILABLE_MODELS,
    index=0,
)

temperature = st.sidebar.slider(
    "Temperature",
    min_value=0.0,
    max_value=1.0,
    value=DEFAULT_TEMPERATURE,
    step=0.1,
    help="Lower values produce more deterministic responses.",
)

st.sidebar.markdown("---")
st.sidebar.subheader("⚡ LangChain Cache Strategy")
cache_selection = st.sidebar.radio(
    "Select Cache Type",
    options=CACHE_OPTIONS,
    index=0,
    help="InMemoryCache (RAM) vs SQLiteCache (Disk database) vs Disabled.",
)

# Reset Session Button
st.sidebar.markdown("---")
if st.sidebar.button("🔄 Reset Session", use_container_width=True):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

st.sidebar.caption("Course Module: Building LLM Applications with LangChain")


# ----------------------------- MAIN PAGE HEADER -----------------------------
st.title("💰 FinWise AI — Smart Budget & Financial Assistant")
st.markdown("Analyze monthly income, expenses, and savings with deterministic Python math and LangChain LLM intelligence.")

# Top Disclaimer Box
st.markdown(f'<div class="disclaimer-box">{EDUCATIONAL_DISCLAIMER_SHORT}</div>', unsafe_allow_html=True)


# ----------------------------- INPUT FORM -----------------------------
with st.form("financial_input_form"):
    st.subheader("📋 Enter Monthly Financial Details & Profile")
    
    col_top1, col_top2, col_top3, col_top4 = st.columns(4)
    
    user_name = col_top1.text_input("User / Profile Name", value="Asad Ashraf", help="Enter your name for personalized financial analysis.")
    selected_currency_label = col_top2.selectbox("Currency", options=list(CURRENCIES.keys()), index=0)
    currency_symbol = CURRENCIES[selected_currency_label]
    financial_goal = col_top3.selectbox("Primary Financial Goal", options=FINANCIAL_GOALS, index=0)
    
    monthly_income = col_top4.number_input(
        f"Monthly Income ({currency_symbol})",
        min_value=0.0,
        value=5000.0,
        step=100.0,
        help="Net or gross monthly earnings.",
    )
    
    col_mid1, col_mid2 = st.columns(2)
    current_savings = col_mid1.number_input(
        f"Current Monthly Savings ({currency_symbol})",
        min_value=0.0,
        value=1000.0,
        step=50.0,
        help="Amount directed to savings/investments monthly.",
    )
    
    st.markdown("##### 💳 Expense Breakdown (10 Categories)")
    
    expenses_input = {}
    cols = st.columns(3)
    
    for idx, (cat_key, cat_label, cat_default) in enumerate(EXPENSE_CATEGORIES):
        col_target = cols[idx % 3]
        val = col_target.number_input(
            f"{cat_label} ({currency_symbol})",
            min_value=0.0,
            value=cat_default,
            step=25.0,
            key=f"input_{cat_key}",
        )
        expenses_input[cat_key] = val
        
    submit_btn = st.form_submit_button("⚡ Analyze Financial Health", type="primary", use_container_width=True)

# ----------------------------- EVALUATION ENGINE -----------------------------
if submit_btn or "analysis_data" in st.session_state:
    
    # 1. Deterministic Python Calculations
    calc = calculate_financials(monthly_income, expenses_input, current_savings)
    expense_text = format_expense_breakdown_text(expenses_input, currency_symbol)
    
    # Store calculated metrics in session state
    st.session_state["calc_data"] = calc
    st.session_state["expense_text"] = expense_text
    
    st.markdown("---")
    st.subheader("📊 1. Deterministic Financial Overview (Python Math)")
    
    m_col1, m_col2, m_col3, m_col4, m_col5, m_col6 = st.columns(6)
    m_col1.metric("Monthly Income", f"{currency_symbol}{calc['monthly_income']:,.2f}")
    m_col2.metric("Total Expenses", f"{currency_symbol}{calc['total_expenses']:,.2f}")
    
    rem_color = "normal" if calc['remaining_income'] >= 0 else "inverse"
    m_col3.metric("Remaining Balance", f"{currency_symbol}{calc['remaining_income']:,.2f}", delta=f"{calc['remaining_income']:,.2f}", delta_color=rem_color)
    
    m_col4.metric("Current Savings", f"{currency_symbol}{calc['savings']:,.2f}")
    m_col5.metric("Savings Ratio", f"{calc['savings_ratio']:.1f}%")
    m_col6.metric("Expense Ratio", f"{calc['expense_ratio']:.1f}%")
    
    # Zero Income Warning
    if calc["is_zero_income"]:
        st.warning("⚠️ **Zero Income Detected:** Expense and savings ratios are set to 0.0% to prevent divide-by-zero errors.")
    elif calc["is_deficit"]:
        st.error(f"🚨 **Deficit Alert:** Monthly expenses exceed income by {currency_symbol}{abs(calc['remaining_income']):,.2f}!")

    # 2. Setup LangChain Cache Strategy
    cache_ok, cache_msg = setup_cache(cache_selection)
    st.info(f"ℹ️ **Cache Strategy:** {cache_msg}")
    
    # Prepare LLM Inputs
    chain_inputs = {
        "user_name": user_name,
        "monthly_income": f"{calc['monthly_income']:,.2f}",
        "total_expenses": f"{calc['total_expenses']:,.2f}",
        "remaining_income": f"{calc['remaining_income']:,.2f}",
        "savings": f"{calc['savings']:,.2f}",
        "savings_ratio": f"{calc['savings_ratio']:.1f}",
        "expense_ratio": f"{calc['expense_ratio']:.1f}",
        "financial_goal": financial_goal,
        "expense_breakdown": expense_text,
        "currency_symbol": currency_symbol,
    }
    
    # 3. Execute LangChain Analysis
    if submit_btn:
        with st.spinner("🤖 Running LangChain LLMChain evaluation & parsing structured JSON..."):
            try:
                llm = get_llm(api_key=api_key, model_name=model_name, temperature=temperature)
                ai_data = execute_financial_analysis_chain(llm, chain_inputs)
                st.session_state["ai_data"] = ai_data
            except Exception as e:
                st.warning(f"⚠️ LLM Call fallback activated (API Key missing or invalid): {str(e)}")
                st.session_state["ai_data"] = DEFAULT_FALLBACK_JSON.copy()
                
    ai_data = st.session_state.get("ai_data", DEFAULT_FALLBACK_JSON.copy())

    # 4. Render AI Financial Dashboard
    st.markdown("---")
    st.subheader(f"🤖 2. LangChain AI Financial Health Dashboard for {user_name}")
    
    score_val = ai_data.get("financial_health_score", 60)
    score_title, score_color, score_desc = get_score_badge(score_val)
    risk_level = ai_data.get("risk_level", "MEDIUM")
    
    dash_col1, dash_col2, dash_col3 = st.columns([2, 2, 2])
    
    with dash_col1:
        st.markdown(f"#### Financial Health Score: **{score_val}/100**")
        st.progress(score_val / 100.0)
        st.markdown(f"<span style='color: {score_color}; font-weight: bold; font-size: 1.2rem;'>{score_title}</span>", unsafe_allow_html=True)
        st.caption(score_desc)
        
    with dash_col2:
        st.markdown("#### Score Comparison")
        st.write(f"- **Python Preliminary Score:** `{calc['preliminary_score']:.1f} / 100`")
        st.write(f"- **AI Financial Health Score:** `{score_val} / 100`")
        st.caption("Python score uses fixed math weights; AI score considers holistic qualitative goal alignment.")
        
    with dash_col3:
        st.markdown("#### Risk Level")
        badge_class = f"risk-badge-{risk_level.lower()}"
        st.markdown(f"<p><span class='{badge_class}'>{risk_level} RISK</span></p>", unsafe_allow_html=True)
        st.caption(f"Evaluated risk posture based on cash flow and debt obligations.")

    # Executive Summary Card & Download Report Button
    sum_col1, sum_col2 = st.columns([4, 1])
    with sum_col1:
        st.info(f"💡 **AI Executive Summary for {user_name}:** {ai_data.get('financial_summary', '')}")
    with sum_col2:
        report_content = f"""==================================================
FINWISE AI — PERSONAL FINANCIAL EVALUATION REPORT
==================================================
User Name: {user_name}
Goal: {financial_goal}
Currency: {currency_symbol}

DETERMINISTIC METRICS (PYTHON):
----------------------------------
Monthly Income:   {currency_symbol}{calc['monthly_income']:,.2f}
Total Expenses:   {currency_symbol}{calc['total_expenses']:,.2f}
Remaining Balance:{currency_symbol}{calc['remaining_income']:,.2f}
Monthly Savings:  {currency_symbol}{calc['savings']:,.2f}
Savings Ratio:    {calc['savings_ratio']:.1f}%
Expense Ratio:    {calc['expense_ratio']:.1f}%
Python Prelim Score: {calc['preliminary_score']:.1f} / 100

AI ANALYSIS & EVALUATION:
----------------------------------
AI Health Score: {score_val} / 100 ({score_title})
Risk Level:      {risk_level} RISK
Executive Summary: {ai_data.get('financial_summary', '')}

TOP PRIORITIES:
{chr(10).join(f"- {p}" for p in ai_data.get('top_priorities', []))}

BUDGET RECOMMENDATIONS:
{chr(10).join(f"- {r}" for r in ai_data.get('budget_recommendations', []))}

SAVINGS STRATEGY:
{chr(10).join(f"- {s}" for s in ai_data.get('savings_strategy', []))}

==================================================
DISCLAIMER: Educational only. Not certified financial advice.
==================================================
"""
        st.download_button(
            label="📥 Export Report",
            data=report_content,
            file_name=f"FinWise_Report_{user_name.replace(' ', '_')}.txt",
            mime="text/plain",
            use_container_width=True,
        )

    # Visual Expense Chart
    st.markdown("#### 📈 Expense Allocation Breakdown")
    exp_df = pd.DataFrame([
        {"Category": cat.replace("_", " ").title(), "Amount": val}
        for cat, val in expenses_input.items() if val > 0
    ])
    
    if not exp_df.empty:
        if HAS_PLOTLY:
            chart_col1, chart_col2 = st.columns(2)
            with chart_col1:
                fig_pie = px.pie(
                    exp_df,
                    values="Amount",
                    names="Category",
                    title="Expense Share by Category",
                    hole=0.4,
                    template="plotly_dark",
                )
                st.plotly_chart(fig_pie, use_container_width=True)
                
            with chart_col2:
                fig_bar = px.bar(
                    exp_df.sort_values("Amount", ascending=True),
                    x="Amount",
                    y="Category",
                    orientation="h",
                    title=f"Category Totals ({currency_symbol})",
                    template="plotly_dark",
                    color="Amount",
                    color_continuous_scale="Viridis",
                )
                st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.bar_chart(exp_df.set_index("Category"))

    # 5. Tabbed Detailed Analysis
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🔍 Category Analysis",
        "🎯 Priorities & Risk",
        "💡 Budget & Savings",
        "📅 Next Month Plan",
        "🌊 Streaming Recommendations",
        "🛠️ LangChain Technical Inspection",
    ])
    
    # Tab 1: Category Analysis Table
    with tab1:
        st.subheader("Category-Level Observations & Recommendations")
        analysis_list = ai_data.get("spending_analysis", [])
        if analysis_list:
            for item in analysis_list:
                with st.expander(f"📌 {item.get('category', 'Category')}", expanded=True):
                    st.write(f"**Observation:** {item.get('observation', '')}")
                    st.write(f"**Recommendation:** {item.get('recommendation', '')}")
        else:
            st.write("No spending analysis data available.")

    # Tab 2: Top Priorities & Risk
    with tab2:
        st.subheader("Top Strategic Priorities")
        priorities = ai_data.get("top_priorities", [])
        for idx, prio in enumerate(priorities, 1):
            st.write(f"**{idx}.** {prio}")
            
    # Tab 3: Budget Recommendations & Savings Strategy
    with tab3:
        b_col1, b_col2 = st.columns(2)
        with b_col1:
            st.subheader("💡 Budget Recommendations")
            for rec in ai_data.get("budget_recommendations", []):
                st.write(f"• {rec}")
        with b_col2:
            st.subheader("🏦 Savings Improvement Strategy")
            for strat in ai_data.get("savings_strategy", []):
                st.write(f"• {strat}")

    # Tab 4: Next Month Plan
    with tab4:
        st.subheader("📅 Actionable Next Month Step-by-Step Plan")
        for step_idx, step in enumerate(ai_data.get("next_month_action_plan", []), 1):
            st.checkbox(f"Step {step_idx}: {step}", key=f"action_step_{step_idx}")

    # Tab 5: Streaming Recommendations (llm.stream + st.write_stream)
    with tab5:
        st.subheader("🌊 Real-Time Recommendation Stream")
        st.caption("Demonstrating LangChain llm.stream() piped directly into Streamlit st.write_stream()")
        
        if st.button("▶️ Generate Live Streaming Narrative"):
            try:
                llm_stream = get_llm(api_key=api_key, model_name=model_name, temperature=temperature)
                st.write_stream(stream_financial_recommendations(llm_stream, chain_inputs))
            except Exception as ex:
                st.error(f"Streaming error (check API Key): {str(ex)}")

    # Tab 6: LangChain Technical Inspection
    with tab6:
        st.subheader("🛠️ LangChain Rubric Verification & Prompt Inspection")
        st.markdown("Inspect exact LangChain PromptTemplate, ChatPromptTemplate, and Message objects utilized in this run.")
        
        st.markdown("##### 1. Standalone Single-String PromptTemplate Formatting")
        formatted_single_prompt = demonstrate_prompt_template_formatting(chain_inputs)
        st.code(formatted_single_prompt, language="text")
        
        st.markdown("##### 2. Explicit SystemMessage, HumanMessage, and AIMessage Object Flow")
        msgs = demonstrate_message_objects(chain_inputs)
        for msg in msgs:
            st.text(f"[{msg.__class__.__name__}]:")
            st.info(msg.content)
            
        st.markdown("##### 3. Raw Structured JSON Output Parsed Safely")
        st.json(ai_data)

# ----------------------------- FOOTER & DISCLAIMER -----------------------------
st.markdown("---")
st.caption(EDUCATIONAL_DISCLAIMER_FULL)
