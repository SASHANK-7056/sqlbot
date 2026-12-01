
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables
load_dotenv(Path(__file__).with_name(".env"))

# Database and model configuration
DB_PATH = Path(__file__).with_name("sales.db")
MODEL = "gemini-3.5-flash-lite"
GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"

SCHEMA = """
customers (id, name, email, city)
orders (id, customer_id, product, amount, order_date)
Relationship: orders.customer_id references customers.id
"""

SYSTEM_PROMPT = f"""Convert the user's question into one SQLite query.
Use only this schema:
{SCHEMA}
Return only SQL, with no markdown or explanation.
Generate read-only SELECT queries only.
Never generate INSERT, UPDATE, DELETE, or DROP.
"""

# Read-only SQL permissions
READ_ONLY_ACTIONS = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
}

if hasattr(sqlite3, "SQLITE_RECURSIVE"):
    READ_ONLY_ACTIONS.add(sqlite3.SQLITE_RECURSIVE)


# Initialize Gemini client
def generate_sql(question):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add your Gemini API key to the .env file."
        )

    client = genai.Client(api_key=api_key)

    prompt = f"""
    {SYSTEM_PROMPT}

    User Question:
    {question}
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0
        ),
    )

    sql = (response.text or "").strip()

    if not sql:
        raise RuntimeError("The model returned an empty SQL query.")

    # Remove markdown code fences if returned unexpectedly
    if sql.startswith("```"):
        sql = sql.replace("```sql", "").replace("```", "").strip()

    return sql


# Read-only SQL authorizer
def _read_only_authorizer(
    action, _arg1, _arg2, _database, _trigger
):
    if action in READ_ONLY_ACTIONS:
        return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY


# Execute SQL query on sales.db
def run_query(sql):

    if not DB_PATH.is_file():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. Run create_db.py first."
        )

    database_uri = DB_PATH.resolve().as_uri() + "?mode=ro"

    with closing(sqlite3.connect(database_uri, uri=True)) as connection:

        connection.row_factory = sqlite3.Row

        connection.set_authorizer(_read_only_authorizer)

        cursor = connection.execute(sql)

        return [
            dict(row) for row in cursor.fetchmany(50)
        ]


def _print_colored(message, color):
    print(f"{color}{message}{RESET}")


def print_schema():
    _print_colored("Database schema:", GREEN)
    print("customers (id, name, email, city)")
    print("orders (id, customer_id, product, amount, order_date)")
    print("Relationship: orders.customer_id references customers.id")


def print_results(results):
    if not results:
        _print_colored("No rows returned.", GREEN)
        return

    columns = list(results[0])
    rows = [
        [str(row.get(column, "")).replace("\r", "\\r").replace("\n", "\\n") for column in columns]
        for row in results
    ]
    widths = [
        max(len(column), *(len(row[index]) for row in rows))
        for index, column in enumerate(columns)
    ]
    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"

    print(separator)
    print("| " + " | ".join(column.ljust(widths[index]) for index, column in enumerate(columns)) + " |")
    print(separator)
    for row in rows:
        print("| " + " | ".join(value.ljust(widths[index]) for index, value in enumerate(row)) + " |")
    print(separator)
    _print_colored(f"{len(rows)} row(s) returned.", GREEN)


def main():
    _print_colored("Welcome to the customers and orders SQL assistant!", GREEN)
    print("Commands: schema (show tables), quit/exit (close the program)")
    print_schema()

    while True:
        try:
            question = input("Enter your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            _print_colored("Goodbye.", GREEN)
            break

        command = question.lower()
        if command in {"quit", "exit"}:
            _print_colored("Goodbye.", GREEN)
            break
        if command == "schema":
            print_schema()
            continue
        if not question:
            _print_colored("Please enter a question or command.", RED)
            continue

        try:
            sql = generate_sql(question)
            print(f"\nSQL:\n{sql}\n")
            print_results(run_query(sql))
        except Exception as error:
            _print_colored(f"Error: {error}", RED)


if __name__ == "__main__":
    main()
