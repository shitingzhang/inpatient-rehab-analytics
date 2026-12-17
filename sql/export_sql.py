"""Export the seven descriptive queries in one complete run."""

from contextlib import closing
from pathlib import Path
import re
import sqlite3

import pandas as pd

from src.utils import DB, OUTPUT

SQL = Path("sql/analytical_queries.sql")

FILES = [f"query_{i:02d}.csv" for i in range(1, 8)]


def read_queries():
    """The numbered headings in the SQL file delimit the queries."""
    sql = SQL.read_text(encoding="utf-8")
    parts = re.split(r"^-- Query (\d+):.*$", sql, flags=re.MULTILINE)
    names = [f"query_{int(n):02d}.csv" for n in parts[1::2]]
    if names != FILES:
        raise ValueError("Expected queries 01 to 07 in order")
    return zip(names, parts[2::2], strict=True)


def execute_sql_analytics():
    dest = OUTPUT / "sql"
    dest.mkdir(parents=True, exist_ok=True)
    database = DB.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(database, uri=True)) as conn:
        for filename, query in read_queries():
            table = pd.read_sql_query(query, conn)
            table.to_csv(dest / filename, index=False)
            print(filename, len(table), "rows")


if __name__ == "__main__":
    execute_sql_analytics()
