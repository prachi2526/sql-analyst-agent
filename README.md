# SQL Business Analyst Agent 📊

A natural language business intelligence agent that lets non-technical users query a relational database in plain English and receive structured, data-driven insights — zero SQL knowledge required.

**Live demo:** [huggingface.co/spaces/PrachiAnush/sql-analyst-agent](https://huggingface.co/spaces/PrachiAnush/sql-analyst-agent)

---

## What it does

You type a business question like:

> *"Who are the top 3 customers by total spend?"*

The agent figures out which tables to look at, writes the correct SQL, runs it against the Northwind database, and returns:

> *"The top 3 customers by total spend are: QUICK-Stop ($117,483), Ernst Handel ($113,236), and Save-a-lot Markets ($111,786)."*

No SQL. No schema knowledge. Just plain English in, business insight out.

---

## Architecture

```
User question
      │
      ▼
┌─────────────────────────────────┐
│         Streamlit UI            │  ← app.py
│   (text input + example Qs)    │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│      LangChain SQL Agent        │  ← agent.py
│                                 │
│  1. sql_db_list_tables          │  Lists all tables
│  2. sql_db_schema               │  Inspects columns + sample rows
│  3. sql_db_query_checker        │  Validates SQL before running
│  4. sql_db_query                │  Executes and returns results
└────────┬────────────────┬───────┘
         │                │
         ▼                ▼
  Groq API           northwind.db
  Llama 3.3 70B      SQLite database
  (the brain)        (the data)
```

The agent doesn't guess — it **inspects the schema first**, writes SQL based on what it actually finds, validates the query, then executes it. This eliminates hallucinated column names, a common failure mode in text-to-SQL systems.

---

## Tech stack

| Component | Technology |
|---|---|
| LLM | Llama 3.3 70B via Groq API |
| Agent framework | LangChain SQL Agent (`create_sql_agent`) |
| Database | Northwind SQLite (13-table normalized schema) |
| Frontend | Streamlit |
| Deployment | Hugging Face Spaces |

---

## Project structure

```
sql-analyst-agent/
├── agent.py          ← Core SQL agent logic
├── app.py            ← Streamlit UI
├── northwind.db      ← SQLite database (tracked via Git LFS)
├── requirements.txt
└── README.md
```

---

## Key design decisions

### Schema-aware agent with sample row injection

```python
db = SQLDatabase.from_uri(
    "sqlite:///northwind.db",
    sample_rows_in_table_info=2
)
```

Passing `sample_rows_in_table_info=2` shows the agent real data from each table before it writes any SQL. This teaches it the exact column names, data formats, and value ranges — so it never guesses a column called `customer_id` when the real column is `CustomerID`.

### Custom system prompt constraints

```python
agent = create_sql_agent(
    llm=llm,
    db=db,
    agent_type="openai-tools",
    verbose=True,
    prefix="""You are a business analyst working with the Northwind SQLite database.
Table names are case-sensitive. Always use exact table names: Customers, Orders, Products,
Employees, Suppliers, Categories, Shippers, Regions, Territories, [Order Details].
Use sql_db_list_tables first, then sql_db_schema to inspect columns before writing any query.
Never guess column names. Always inspect the schema first."""
)
```

The prefix enforces a strict workflow: list tables → inspect schema → write SQL → validate → execute. Without this, the agent sometimes skips schema inspection and hallucinates column names.

### Temperature = 0 for determinism

```python
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)
```

SQL generation requires determinism. `temperature=0` ensures the agent produces the same query for the same question rather than introducing randomness that could break valid SQL.

---

## The Northwind database

Northwind is a fictional food import/export company created by Microsoft as a standard practice dataset. It contains 13 interconnected tables:

| Table | Description | Rows |
|---|---|---|
| Customers | Companies that place orders | 91 |
| Orders | Order headers (date, customer, employee) | 830 |
| Order Details | Line items per order (product, qty, price) | 2,155 |
| Products | Catalog of items sold | 77 |
| Employees | Staff who process orders | 9 |
| Suppliers | Companies that supply products | 29 |
| Categories | Product categories | 8 |
| Shippers | Shipping companies | 3 |
| Regions | Sales territories | 4 |

Tables are joined via foreign keys — for example, `Orders.CustomerID` → `Customers.CustomerID`. The agent navigates these joins automatically.

---

## Example questions you can ask

```
Which country has the most customers?
What are the top 5 best-selling products by revenue?
Which employee has processed the most orders?
What is the average order value by country?
Which product category generates the most revenue?
Who are the top 3 customers by total spend?
Which supplier provides the most products?
What percentage of orders were shipped late?
Which products have never been ordered?
What is the month-over-month revenue trend?
```

---

## How to run locally

### 1. Clone the repo

```bash
git clone https://github.com/prachi2526/sql-analyst-agent
cd sql-analyst-agent
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your API key

Create a `.env` file:

```
GROQ_API_KEY=your_groq_api_key_here
```

Get a free Groq API key at [console.groq.com](https://console.groq.com).

### 5. Run the app

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Requirements

```
langchain
langchain-groq
langchain-community
streamlit
sqlalchemy
python-dotenv
```

---

## Deployment

Deployed on Hugging Face Spaces with:
- `northwind.db` tracked via **Git LFS** (file is 25MB, exceeds HF's 10MB limit for regular git)
- `GROQ_API_KEY` stored as a **HF repository secret** — never in code

---

## What makes this different from a simple chatbot

| Capability | Simple chatbot | This agent |
|---|---|---|
| Answers from training data | ✅ | ✅ |
| Queries a real database | ❌ | ✅ |
| Writes and executes SQL | ❌ | ✅ |
| Handles schema inspection | ❌ | ✅ |
| Validates SQL before running | ❌ | ✅ |
| Returns up-to-date data | ❌ | ✅ |

The agent autonomously decides what tools to use and in what order — this is what distinguishes it from a retrieval or prompt-completion system.

---

## Roadmap

- [ ] Add support for uploading custom CSV datasets
- [ ] Implement query history and session memory
- [ ] Add chart generation for numerical results (Plotly)
- [ ] Build a Critic agent that validates business logic of the answer
- [ ] Add LangSmith tracing for observability

---

## Author

**Prachi Gautam Tambe** — AI & Data Engineering  
[github.com/prachi2526](https://github.com/prachi2526) · prachitambe97@gmail.com
