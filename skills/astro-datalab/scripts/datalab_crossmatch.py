# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = ["astro-datalab>=2.24"]
# ///
"""Crossmatch a local catalog against an Astro Data Lab table (nearest neighbour, Q3C).

    uv run scripts/datalab_crossmatch.py my_targets.csv --table ls_dr9.tractor \\
        --columns ls_id,type,flux_g,flux_r,flux_z --radius 1.0 --output matched.fits
    uv run scripts/datalab_crossmatch.py galaxies.fits --ra-column ra_deg --dec-column dec_deg \\
        --table gaia_dr3.gaia_source --columns source_id,phot_g_mean_mag --prefix gaia_

Uploads the id/ra/dec columns to MyDB (needs a login), adds a Q3C index, finds the nearest
row of --table within --radius arcsec for every source, joins the result back onto the full
local catalog (unmatched rows keep NULLs, match_distance_arcsec is NULL) and drops the MyDB
table unless --keep-mydb is given. Rows of the local catalog with NULL coordinates are skipped.

The match runs as a sync query (at most 600 s). An async version of the same join did not finish
in 15 minutes when the sync one took 0.9 s, so there is no --async option.
"""

import argparse
import time
from pathlib import Path

from datalab_helpers import (
    drop_mydb_table,
    login_from_environment,
    read_local_catalog,
    run_query,
    save_table,
    sql_identifier,
    upload_to_mydb,
)


def nearest_neighbour_sql(
    upload: str, table: str, columns: list[str], ra_column: str, dec_column: str, radius: float
) -> str:
    """Nearest row of ``table`` for every uploaded source; unmatched sources are absent."""
    selected = ", ".join(f"t.{column}" for column in columns)
    distance = f"q3c_dist(u.ra, u.dec, t.{ra_column}, t.{dec_column})"
    return f"""
SELECT DISTINCT ON (u.upload_id) u.upload_id, {selected}, {distance} * 3600 AS match_distance_arcsec
FROM mydb://{upload} AS u
JOIN {table} AS t ON q3c_join(u.ra, u.dec, t.{ra_column}, t.{dec_column}, {radius / 3600:.10f})
ORDER BY u.upload_id, match_distance_arcsec
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("catalog", type=Path, help="local .csv, .fits or .ecsv catalog")
    parser.add_argument("--table", required=True, help="Data Lab table, e.g. ls_dr9.tractor")
    parser.add_argument("--columns", required=True, help="comma-separated columns of --table")
    parser.add_argument("--radius", type=float, default=1.0, help="match radius in arcsec")
    parser.add_argument("--output", type=Path, required=True, help=".csv, .fits or .ecsv")
    parser.add_argument("--ra-column", default="ra")
    parser.add_argument("--dec-column", default="dec")
    parser.add_argument("--table-ra-column", default="ra")
    parser.add_argument("--table-dec-column", default="dec")
    parser.add_argument("--prefix", default="", help="prefix for the matched column names")
    parser.add_argument("--timeout", type=int, default=600, help="seconds, at most 600")
    parser.add_argument("--keep-mydb", action="store_true", help="keep the uploaded MyDB table")
    arguments = parser.parse_args()

    columns = [column.strip() for column in arguments.columns.split(",") if column.strip()]
    renamed = {
        column: f"{arguments.prefix}{column}" for column in [*columns, "match_distance_arcsec"]
    }
    catalog = read_local_catalog(arguments.catalog).reset_index(drop=True)
    clashes = sorted(set(renamed.values()) & set(catalog.columns))
    if clashes:
        raise SystemExit(f"Matched columns {clashes} already exist in the catalog; use --prefix")

    user = login_from_environment(required=True)
    positions = catalog[[arguments.ra_column, arguments.dec_column]].astype("float64")
    upload = positions.rename(columns={arguments.ra_column: "ra", arguments.dec_column: "dec"})
    upload.insert(0, "upload_id", range(len(upload)))
    upload = upload.dropna()
    print(f"Data Lab user: {user}; {len(upload)} of {len(catalog)} sources have coordinates")

    # A unique name, because an aborted or concurrent job can keep a lock on an older upload.
    upload_table = sql_identifier(
        f"xmatch_{arguments.catalog.stem}_{time.strftime('%Y%m%d%H%M%S')}"
    )
    sql = nearest_neighbour_sql(
        upload_table,
        arguments.table,
        columns,
        arguments.table_ra_column,
        arguments.table_dec_column,
        arguments.radius,
    )

    start = time.perf_counter()
    upload_to_mydb(upload_table, upload, "ra", "dec")
    try:
        matched = run_query(sql, timeout=arguments.timeout)
    finally:
        if not arguments.keep_mydb:
            drop_mydb_table(upload_table)

    matched = matched.rename(columns=renamed)
    result = catalog.merge(matched, how="left", left_index=True, right_on="upload_id")
    result = result.drop(columns="upload_id").reset_index(drop=True)
    save_table(result, arguments.output)

    distance_column = f"{arguments.prefix}match_distance_arcsec"
    n_matched = int(result[distance_column].notna().sum())
    print(
        f"[{time.perf_counter() - start:6.1f} s] {n_matched} of {len(result)} sources matched "
        f"within {arguments.radius} arcsec of {arguments.table}; wrote {arguments.output}"
    )


if __name__ == "__main__":
    main()
