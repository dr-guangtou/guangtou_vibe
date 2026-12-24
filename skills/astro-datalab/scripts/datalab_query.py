# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = ["astro-datalab>=2.24"]
# ///
"""Run one SQL query on Astro Data Lab and print or save the result.

    uv run scripts/datalab_query.py "SELECT COUNT(*) FROM desi_dr1.zpix WHERE zcat_primary"
    uv run scripts/datalab_query.py --sql-file query.sql --output result.fits
    uv run scripts/datalab_query.py --sql-file query.sql --async --timeout 7200 --output out.csv
    uv run scripts/datalab_query.py --sql-file long.sql --mydb staged_table

Sync queries stop after 600 s but accept full PostgreSQL. Async queries run up to 24 h but only
take plain SELECTs (no casts, WITH, window functions, LATERAL, ILIKE) shorter than about 1030
URL-encoded characters. For a complex, slow query, store pieces with --mydb (sync) and fetch the
simple "SELECT * FROM mydb://staged_table" with --async.
"""

import argparse
from pathlib import Path

from datalab_helpers import (
    login_from_environment,
    run_async_query,
    run_query,
    save_query_to_mydb,
    save_table,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("sql", nargs="?", help="SQL text (PostgreSQL dialect with Q3C)")
    source.add_argument("--sql-file", type=Path, help="file holding the SQL")
    parser.add_argument("--output", type=Path, help="write .csv, .fits or .ecsv")
    parser.add_argument("--async", dest="use_async", action="store_true", help="async job")
    parser.add_argument("--mydb", help="store the result server-side as mydb://<name>")
    parser.add_argument("--timeout", type=int, help="seconds (default 600 sync, 3600 async)")
    parser.add_argument("--max-rows-shown", type=int, default=20)
    arguments = parser.parse_args()

    sql = arguments.sql_file.read_text() if arguments.sql_file else arguments.sql
    user = login_from_environment(required=arguments.mydb is not None)
    print(f"Data Lab user: {user or 'anonymous'}")

    if arguments.mydb:
        save_query_to_mydb(sql, arguments.mydb, timeout=arguments.timeout or 600)
        return
    if arguments.use_async:
        result = run_async_query(sql, timeout=arguments.timeout or 3600)
    else:
        result = run_query(sql, timeout=arguments.timeout or 600)

    if arguments.output:
        save_table(result, arguments.output)
        print(f"wrote {len(result)} rows x {len(result.columns)} columns to {arguments.output}")
    else:
        print(result.head(arguments.max_rows_shown).to_string(index=False))


if __name__ == "__main__":
    main()
