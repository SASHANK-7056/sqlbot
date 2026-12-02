# Text-to-SQL Python Project

A command-line assistant that turns questions about sample customer and order data into SQLite `SELECT` queries using Google Gemini, then displays the results in a readable table.

## Features

- Converts natural-language questions into SQL for the included SQLite schema.
- Queries the `customers` and `orders` tables in `text_to_sql/sales.db`.
- Uses a read-only database connection and a SQLite authorizer that rejects non-read operations.
- Prints generated SQL and up to 50 result rows.
- Supports `schema`, `quit`, and `exit` commands in the interactive prompt.

## Technologies

- Python
- SQLite
- Google Gemini API (`google-genai`)
- `python-dotenv` for local environment configuration

## Project structure

```text
sqlbot/
├── .env.example
├── README.md
├── sql_prompt.txt
└── text_to_sql/
    ├── .gitignore
    ├── create_db.py
    ├── requirements.txt
    ├── sales.db
    └── text_to_sql.py
```

The application uses `sales.db`. `create_db.py` creates and seeds that database with sample customers and orders if it is missing. The root and application `.gitignore` files exclude local environment files and Python-generated files.

## Database schema

- `customers` — `id`, `name`, `email`, `city`
- `orders` — `id`, `customer_id`, `product`, `amount`, `order_date`
- Relationship: `orders.customer_id` references `customers.id`

## Installation

Run these commands from the project root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r .\text_to_sql\requirements.txt
```

If PowerShell prevents virtual-environment activation, you can still use the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\text_to_sql\requirements.txt
```

## Gemini API setup

1. Copy `.env.example` to `text_to_sql\.env` only if that local file does not already exist. The application reads its environment file from the same folder as `text_to_sql.py`.
2. Open `text_to_sql\.env` and set `GEMINI_API_KEY` to your own Gemini API key.
3. Keep the real key in `text_to_sql\.env`; do not commit or share it. The `.env` ignore rules exclude it from Git.

For a new local setup, these PowerShell commands preserve an existing `.env`:

```powershell
if (-not (Test-Path .\text_to_sql\.env)) {
    Copy-Item .\.env.example .\text_to_sql\.env
}
notepad .\text_to_sql\.env
```

The application currently requests the `gemini-3.5-flash-lite` model.

## Create the sample database (if needed)

The repository includes `text_to_sql/sales.db`. If it is missing, initialize it from the project root:

```powershell
python .\text_to_sql\create_db.py
```

This script inserts the project's sample customer and order records into `sales.db`.

## Run the project

From the project root, with the virtual environment active and `text_to_sql\.env` configured, run:

```powershell
python .\text_to_sql\text_to_sql.py
```

Enter a question at the prompt, for example:

```text
How many customers are in each city?
```

The assistant prints the generated SQL and its results. Enter `schema` to display the tables and columns, or `quit` / `exit` to close the program.

## Example SQL queries

These are examples of read-only queries that fit the included schema:

**Count customers by city**

```sql
SELECT city, COUNT(*) AS customer_count
FROM customers
GROUP BY city
ORDER BY customer_count DESC
LIMIT 50;
```

**Total sales by product**

```sql
SELECT product, SUM(amount) AS total_sales
FROM orders
GROUP BY product
ORDER BY total_sales DESC
LIMIT 50;
```

**Customers ranked by order spend**

```sql
SELECT c.name, SUM(o.amount) AS total_spent
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY total_spent DESC
LIMIT 50;
```
