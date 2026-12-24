# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = ["astro-datalab>=2.24"]
# ///
"""Browse Astro Data Lab metadata: schemas, tables with row counts, and columns.

    uv run scripts/datalab_describe.py                         # every schema
    uv run scripts/datalab_describe.py desi_dr1                # tables, row counts, descriptions
    uv run scripts/datalab_describe.py desi_dr1.zpix           # columns of one table
    uv run scripts/datalab_describe.py desi_dr1 --search mass  # columns matching a pattern
    uv run scripts/datalab_describe.py ls_dr9.tractor --output tractor_columns.csv

Reads TAP_SCHEMA and the Data Lab ``tbl_stat`` table; row counts are planner estimates.
"""

import argparse
from pathlib import Path

import pandas as pd
from datalab_helpers import login_from_environment, run_query, save_table


def list_schemas() -> pd.DataFrame:
    return run_query(
        "SELECT schema_name, description FROM tap_schema.schemas ORDER BY schema_name",
        verbose=False,
    )


def list_tables(schema: str) -> pd.DataFrame:
    tables = run_query(
        "SELECT table_name, description FROM tap_schema.tables "
        f"WHERE schema_name = '{schema}' ORDER BY table_name",
        verbose=False,
    )
    sizes = run_query(
        f"SELECT tbl_name, nrows FROM tbl_stat WHERE schema = '{schema}'", verbose=False
    )
    sizes["table_name"] = schema + "." + sizes["tbl_name"]
    merged = tables.merge(sizes[["table_name", "nrows"]], on="table_name", how="left")
    return merged[["table_name", "nrows", "description"]]


def list_columns(
    table: str | None = None, schema: str | None = None, pattern: str | None = None
) -> pd.DataFrame:
    conditions = []
    if table:
        conditions.append(f"table_name = '{table}'")
    if schema:
        conditions.append(f"table_name LIKE '{schema}.%'")
    if pattern:
        conditions.append(f"(column_name ILIKE '%{pattern}%' OR description ILIKE '%{pattern}%')")
    return run_query(
        "SELECT table_name, column_name, datatype, indexed, unit, description "
        f"FROM tap_schema.columns WHERE {' AND '.join(conditions)} "
        "ORDER BY table_name, column_name",
        verbose=False,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", nargs="?", help="schema (desi_dr1) or table (desi_dr1.zpix)")
    parser.add_argument("--search", help="case-insensitive pattern for column names/descriptions")
    parser.add_argument("--output", type=Path, help="save the listing as .csv, .fits or .ecsv")
    arguments = parser.parse_args()
    login_from_environment()

    target = arguments.target
    if target is None:
        listing = list_schemas()
    elif arguments.search:
        is_table = "." in target
        listing = list_columns(
            table=target if is_table else None,
            schema=None if is_table else target,
            pattern=arguments.search,
        )
    elif "." in target:
        listing = list_columns(table=target)
        indexed = listing.loc[listing["indexed"] == 1, "column_name"].tolist()
        print(f"{target}: {len(listing)} columns; indexed: {', '.join(indexed) or 'none'}")
    else:
        listing = list_tables(target)

    if listing.empty:
        raise SystemExit(f"Nothing found for {target!r}; check the name with no argument first.")
    if arguments.output:
        save_table(listing, arguments.output)
        print(f"wrote {len(listing)} rows to {arguments.output}")
    else:
        with pd.option_context("display.max_colwidth", 80, "display.width", 200):
            print(listing.to_string(index=False))


if __name__ == "__main__":
    main()
