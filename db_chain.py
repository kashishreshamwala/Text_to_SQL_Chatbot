import os
from dotenv import load_dotenv

from langchain_community.utilities import SQLDatabase
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# ---------- LOAD ENV VARIABLES ----------
load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

# ---------- DATABASE ----------
db_uri = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

db = SQLDatabase.from_uri(db_uri)

# ---------- LLM ----------
llm = ChatOllama(
    model="llama3",
    temperature=0
)

# ---------- PROMPT ----------
prompt = PromptTemplate.from_template("""
You are a MySQL expert.
Given a question, generate ONLY the SQL query.
Do NOT include explanations or markdown.

Schema:
{schema}

Question:
{question}

SQL:
""")

def get_schema(_):
    return db.get_table_info()

# ---------- SQL GENERATION CHAIN ----------
sql_chain = (
    RunnablePassthrough.assign(schema=get_schema)
    | prompt
    | llm
    | StrOutputParser()
)

def clean_sql(sql: str) -> str:
    """
    Ensures ONLY executable SQL is returned
    """
    sql = sql.strip()

    # Remove markdown if present
    if "```" in sql:
        sql = sql.split("```")[1]

    # Remove common LLM phrases
    bad_prefixes = [
        "Here is the SQL query:",
        "SQL Query:",
        "Answer:",
    ]
    for bp in bad_prefixes:
        sql = sql.replace(bp, "")

    return sql.strip().rstrip(";") + ";"

def ask_db(question: str):
    raw_sql = sql_chain.invoke({"question": question})
    sql_query = clean_sql(raw_sql)
    result = db.run(sql_query)
    return sql_query, result

