"""Export the seven descriptive queries in one complete run."""

import argparse
from contextlib import closing
from pathlib import Path
import re
import sqlite3

import pandas as pd

from src._infra import model_publication as runs
from src._infra.input_provenance import DB, require_database

SQL = Path("sql/analytical_queries.sql")
OUTPUT = Path("data/processed/sql_outputs")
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
    inputs = [DB, SQL, "sql/export_sql.py"]
    with runs.publish_batch(OUTPUT, FILES, inputs) as dest:
        require_database()
        database = Path(DB).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(database, uri=True)) as conn:
            conn.execute("BEGIN")
            for filename, query in read_queries():
                table = pd.read_sql_query(query, conn)
                table.to_csv(dest / filename, index=False)
                print(filename, len(table), "rows")
    print(runs.current_result_dir(OUTPUT))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--show-current", action="store_true")
    flags.add_argument("--show-last-successful", action="store_true")
    args = parser.parse_args()
    if args.show_current:
        print(runs.current_result_dir(OUTPUT))
    elif args.show_last_successful:
        print(runs.last_successful_result_dir(OUTPUT))
    else:
        execute_sql_analytics()
