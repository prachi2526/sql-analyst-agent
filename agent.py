from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()

def build_agent():
    db = SQLDatabase.from_uri(
        "sqlite:///northwind.db",
        sample_rows_in_table_info=2
    )

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY")
    )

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

    return agent

def run_query(question: str) -> str:
    agent = build_agent()
    result = agent.invoke({"input": question})
    return result["output"]