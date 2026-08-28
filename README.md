# 💰 FinWise AI — Smart Personal Financial Analysis & Budget Assistant

https://finwise-assistant.streamlit.app/

![FinWise AI Banner](https://img.shields.io/badge/LangChain-100%25%20Rubric%20Compliant-blue?style=for-the-badge&logo=langchain)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red?style=for-the-badge&logo=streamlit)
![Python](https://img.shields.io/badge/Python-3.10+-yellow?style=for-the-badge&logo=python)

> **IMPORTANT EDUCATIONAL DISCLAIMER**  
> FinWise AI is an educational prototype built to demonstrate LangChain LLM orchestration, structured output parsing, caching, and financial health evaluation. **It does not provide guaranteed financial advice, connect to bank accounts, or execute real transactions.** All users should consult a Certified Financial Planner (CFP) for official financial guidance.

---

## 📌 Project Overview & Industry Scenario

Many individuals struggle to understand their spending patterns, calculate accurate savings ratios, or establish strategic budgets aligned with personal goals. Standard generic advice online lacks personalization based on real user numbers.

**FinWise AI** bridges this gap by combining **deterministic Python calculations** (for mathematical precision) with **LangChain-powered LLMs** (for personalized educational advice and strategic action plans).

---

## 🏗️ Project Folder Architecture

```text
finwise_ai/
│
├── app.py                      # Main Streamlit Dashboard UI
├── requirements.txt            # Python Dependencies
├── .env.example                # Template for environment key configuration
├── .gitignore                  # Excludes .env, *.db, and cache directories
├── README.md                   # Complete Documentation & Rubric Walkthrough
│
├── src/
│   ├── __init__.py
│   ├── config.py              # Application settings, currencies & constants
│   ├── financial_calculator.py# Deterministic Python math (zero-income safe)
│   ├── prompts.py             # PromptTemplate & ChatPromptTemplate definitions
│   ├── chains.py              # ChatOpenAI, LLMChain, streaming & message demos
│   ├── cache_manager.py       # InMemoryCache & SQLiteCache manager
│   └── utils.py               # Safe JSON validation & defensive fallback parser
│
└── docs/
    └── FinTech_AI_Assignment.pdf # Assignment specification document
```

---

## ⚙️ Key Technical Concepts Explained

### 1. Deterministic Python Calculations vs. AI-Generated Insights
- **Python Calculations (`src/financial_calculator.py`)**: Computes exact totals, net remaining cash flow, savings ratio, expense ratio, and rule-based preliminary health score (0-100). These are **100% deterministic**—the same numbers always yield identical results. Includes explicit divide-by-zero protection when `monthly_income == 0`.
- **AI-Generated Insights (`src/chains.py`)**: Reads the computed numbers and generates structured educational feedback (JSON schema) and streaming narrative recommendations. The LLM is **never allowed to recalculate basic sums** to prevent mathematical hallucinations.

### 2. LangChain Caching (`InMemoryCache` vs. `SQLiteCache`)
LangChain inspects a registered global cache before executing any LLM call:
| Feature | `InMemoryCache` | `SQLiteCache` |
| :--- | :--- | :--- |
| **Storage Location** | System RAM | Local Disk File (`.langchain_cache.db`) |
| **Speed** | Fastest (Microseconds) | Fast (Milliseconds) |
| **Session Persistence** | Lost when app restarts | Survives app restarts |
| **Use Case** | Single-session fast prototyping | Cost reduction across multiple sessions |

---

## 🚀 Quickstart & Installation

### 1. Clone & Set Up Environment
```bash
git clone <repository_url>
cd "Fin tech"
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Key
Copy `.env.example` to `.env` and insert your OpenAI API Key:
```env
OPENAI_API_KEY=sk-proj-your-actual-api-key-here
DEFAULT_MODEL_NAME=gpt-4o-mini
DEFAULT_TEMPERATURE=0.3
```

### 4. Run Application
```bash
streamlit run app.py
```

---

## 📊 Evaluation Rubric (100 Marks Compliance Checklist)

| Rubric Criterion | Marks | Implementation Details |
| :--- | :---: | :--- |
| **Streamlit UI & UX** | 15 | Professional dark-theme dashboard with sidebar controls, metrics, Plotly charts, expandable tabs, and disclaimers. |
| **Financial Calculations** | 10 | Complete deterministic logic in `financial_calculator.py` with zero-income protection and heuristic scoring. |
| **ChatOpenAI Integration** | 10 | Initialized via `langchain_openai.ChatOpenAI` in `chains.py` with model selection and temperature controls. |
| **PromptTemplate** | 10 | Reusable `SINGLE_STRING_PROMPT_TEMPLATE` in `prompts.py` formatted with all 8 required variables. |
| **ChatPromptTemplate & Message Handling** | 10 | `FINANCIAL_CHAT_PROMPT` in `prompts.py` + explicit `SystemMessage`, `HumanMessage`, `AIMessage` flow demonstration. |
| **LLMChain** | 10 | Explicit reusable `LLMChain` class in `chains.py` processing structured inputs and outputs. |
| **Structured JSON Output** | 10 | Enforced JSON schema in system prompt; defensively parsed and validated in `utils.py` with zero-crash fallback. |
| **Streaming Output** | 10 | Generator function using `llm.stream()` rendered live via `st.write_stream()`. |
| **Caching Implementation** | 10 | Dynamic runtime toggling between `InMemoryCache`, `SQLiteCache`, and `Disabled` via `cache_manager.py`. |
| **Code Quality & Docs** | 5 | Fully modular structure (`src/`), clean PEP-8 code, inline docstrings, `.gitignore`, and detailed `README.md`. |

---

## 🧪 Verified Test Scenarios

1. **High Savings Profile**: Income 8,000, Expenses 2,000, Savings 2,000 → Savings Ratio 25%, High Score, LOW Risk.
2. **Deficit Spending**: Income 2,000, Expenses 2,600 → Negative Balance (-600), Expense Ratio 130%, Low Score, HIGH/CRITICAL Risk.
3. **Heavy Debt Burden**: Income 5,000, Debt 2,500 → Debt Ratio 50%, High Risk flag for debt payoff prioritization.
4. **Balanced Budget**: Income 4,000, Savings 1,200 → Savings Ratio 30%, Strong score, reinforce positive habits.
5. **Zero Income Edge Case**: Income 0, Expenses 500 → Divide-by-zero protection activated, zero ratios safely computed without error.
