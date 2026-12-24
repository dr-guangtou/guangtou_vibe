"""Shared helpers for the astro-datalab skill scripts (NOIRLab Astro Data Lab).

Credentials come from the ``ASTRO_DATALAB_USER`` and ``ASTRO_DATALAB_PASS`` environment
variables. Without them, queries run anonymously, which is enough for SELECT on public tables
but not for MyDB. ``authClient.login`` caches the token in plain text in ``~/.datalab/``; later
``queryClient`` calls in any process reuse it. Never print the token or those files.
"""

import io
import os
import re
import time
from pathlib import Path
from urllib.parse import quote_plus

import numpy as np
import pandas as pd
from astropy.table import Column, MaskedColumn, Table
from dl import authClient, queryClient
from dl.Util import def_token

DATALAB_CONFIG_DIRECTORY = Path.home() / ".datalab"

# The client sends the SQL in the URL of a GET request. Async submissions return
# "502 Bad Gateway" once the URL-encoded SQL exceeds about 1030 characters (bisected on
# 2026-10-25 with astro-datalab 2.24.0); sync queries of 6200 encoded characters still work.
ASYNC_SQL_MAX_ENCODED_LENGTH = 1000
SYNC_TIMEOUT_MAX_SECONDS = 600


def login_from_environment(required: bool = False, force: bool = False) -> str | None:
    """Make sure a Data Lab session exists and return the user name, or None if anonymous."""
    user = os.environ.get("ASTRO_DATALAB_USER")
    password = os.environ.get("ASTRO_DATALAB_PASS")
    if not user or not password:
        if required:
            raise RuntimeError(
                "Set ASTRO_DATALAB_USER and ASTRO_DATALAB_PASS: MyDB needs a registered login."
            )
        return None
    cached_token = def_token(None)
    if (
        not force
        and authClient.isValidToken(cached_token)
        and authClient.isTokenLoggedIn(cached_token)
    ):
        return user
    token = authClient.login(user, password)
    if not authClient.isValidToken(token):
        # On failure login() returns an error message instead of a token.
        raise RuntimeError(f"Data Lab login failed for {user}: {token}")
    for path in DATALAB_CONFIG_DIRECTORY.glob("*"):
        if path.is_file():
            path.chmod(0o600)
    return user


def run_query(
    sql: str, timeout: int = SYNC_TIMEOUT_MAX_SECONDS, verbose: bool = True
) -> pd.DataFrame:
    """Run a synchronous SQL query (at most 600 s) and return a DataFrame with nullable dtypes."""
    start = time.perf_counter()
    text = queryClient.query(sql=sql, fmt="csv", timeout=timeout)
    result = parse_csv_result(text)
    if verbose:
        print(f"[{time.perf_counter() - start:6.1f} s] {len(result):>9d} rows <- {one_line(sql)}")
    return result


def run_async_query(
    sql: str, timeout: int = 3600, poll: int = 5, verbose: bool = True
) -> pd.DataFrame:
    """Run an asynchronous SQL query (up to 24 h on the server) and return a DataFrame.

    Async jobs go through a stricter parser (JSQLParser) than sync queries: casts, CTEs, window
    functions, LATERAL, ILIKE and boolean literals fail, and the error comes back as the result
    text instead of an exception, so it is checked here.
    """
    check_async_length(sql)
    start = time.perf_counter()
    text = queryClient.query(sql=sql, fmt="csv", async_=True, wait=True, poll=poll, timeout=timeout)
    if text.startswith("Error"):
        raise RuntimeError(
            f"Async query failed: {one_line(text, 300)}\nAsync jobs accept plain SELECTs only "
            "(no ::casts, CAST, WITH, window functions, LATERAL, ILIKE; write booleans as "
            "col = 'true'). Run it sync, or stage the complex part with save_query_to_mydb."
        )
    result = parse_csv_result(text)
    if verbose:
        print(f"[{time.perf_counter() - start:6.1f} s] {len(result):>9d} rows <- {one_line(sql)}")
    return result


def save_query_to_mydb(sql: str, table: str, timeout: int = SYNC_TIMEOUT_MAX_SECONDS) -> None:
    """Run a query server-side and store the result as ``mydb://table`` (replacing it)."""
    start = time.perf_counter()
    status = queryClient.query(sql=sql, out=f"mydb://{table}", drop=True, timeout=timeout)
    print(f"[{time.perf_counter() - start:6.1f} s] mydb://{table} <- {one_line(sql)} ({status})")
    if table not in mydb_tables():
        raise RuntimeError(f"mydb://{table} was not created (status: {status!r}); logged in?")


def check_async_length(sql: str) -> None:
    encoded_length = len(quote_plus(sql))
    if encoded_length > ASYNC_SQL_MAX_ENCODED_LENGTH:
        raise ValueError(
            f"SQL is {encoded_length} characters once URL-encoded; async submissions longer than "
            "about 1030 fail with '502 Bad Gateway'. Run it sync (up to 600 s), or store it "
            "server-side with save_query_to_mydb and fetch 'SELECT * FROM mydb://name' async."
        )


def parse_csv_result(text: str) -> pd.DataFrame:
    """Parse CSV query output, keeping integers exact when a column contains NULLs.

    ``fmt="pandas"`` turns an integer column with NULLs into float64, which silently drops
    digits from IDs above 2^53 (DESI TARGETID, Legacy Surveys ls_id). Nullable dtypes avoid it.
    Postgres booleans arrive as the strings 't' and 'f'; they are mapped to booleans here.
    """
    result = pd.read_csv(io.StringIO(text), dtype_backend="numpy_nullable")
    for column in result.columns:
        if pd.api.types.is_string_dtype(result[column]):
            values = set(result[column].dropna().unique())
            if values and values <= {"t", "f"}:
                result[column] = result[column].map({"t": True, "f": False}).astype("boolean")
    return result


def save_table(table: pd.DataFrame, path: Path) -> None:
    """Write a DataFrame to .csv, .fits or .ecsv; NULL integers become masked values."""
    suffix = path.suffix.lower()
    path.parent.mkdir(parents=True, exist_ok=True)
    if suffix == ".csv":
        table.to_csv(path, index=False)
        return
    if suffix not in {".fits", ".ecsv"}:
        raise ValueError(f"Unsupported output format {suffix!r}; use .csv, .fits or .ecsv")
    dataframe_to_table(table).write(path, overwrite=True)


def dataframe_to_table(table: pd.DataFrame) -> Table:
    """Convert a DataFrame with nullable dtypes to an astropy Table.

    ``Table.from_pandas`` in astropy 5.3 cannot write nullable pandas columns to FITS, so the
    columns are built by hand: NULL integers and booleans become masked, NULL floats NaN and
    NULL strings empty.
    """
    columns = {}
    for name in table.columns:
        values = table[name]
        missing = values.isna().to_numpy()
        if pd.api.types.is_bool_dtype(values):
            data = values.fillna(False).to_numpy(dtype=bool)
        elif pd.api.types.is_integer_dtype(values):
            numpy_dtype = getattr(values.dtype, "numpy_dtype", values.dtype)
            data = values.fillna(0).to_numpy(dtype=numpy_dtype)
        elif pd.api.types.is_float_dtype(values):
            data = values.to_numpy(dtype="float64", na_value=np.nan)
            missing = None
        else:
            data = values.fillna("").astype(str).to_numpy(dtype=str)
            missing = None
        if missing is not None and missing.any():
            columns[name] = MaskedColumn(data, mask=missing)
        else:
            columns[name] = Column(data)
    return Table(columns)


def read_local_catalog(path: Path) -> pd.DataFrame:
    """Read a local CSV, FITS or ECSV catalog into a DataFrame."""
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path, dtype_backend="numpy_nullable")
    table = Table.read(path)
    for name in table.colnames:
        if table[name].dtype.kind == "S":
            table[name] = table[name].astype(str)
    return table.to_pandas()


def mydb_tables() -> list[str]:
    listing = queryClient.mydb_list()
    if listing.startswith("Error"):
        raise RuntimeError(f"Cannot list MyDB ({listing}); log in first")
    return [] if listing.strip() == "No tables" else listing.split()


def upload_to_mydb(
    table: str, catalog: pd.DataFrame, ra_column: str | None = None, dec_column: str | None = None
) -> None:
    """Upload a DataFrame to MyDB (replacing any table of that name) and Q3C-index it.

    The MyDB functions return error strings instead of raising, so every status is checked.
    """
    start = time.perf_counter()
    status = queryClient.mydb_import(table, catalog, drop=True)
    if status != "OK":
        raise RuntimeError(f"mydb_import({table!r}) failed: {status}")
    if ra_column and dec_column:
        status = queryClient.mydb_index(table, q3c=f"{ra_column},{dec_column}", cluster=True)
        if status != "OK":
            raise RuntimeError(f"mydb_index({table!r}) failed: {status}")
    print(f"[{time.perf_counter() - start:6.1f} s] uploaded {len(catalog)} rows to mydb://{table}")


def drop_mydb_table(table: str) -> None:
    status = queryClient.mydb_drop(table)
    if status != "OK":
        raise RuntimeError(f"mydb_drop({table!r}) failed: {status}")


def q3c_box_condition(
    ra_column: str, dec_column: str, ra_min: float, ra_max: float, dec_min: float, dec_max: float
) -> str:
    """SQL condition selecting rows inside a RA/Dec box through the Q3C polygon index."""
    corners = [ra_min, dec_min, ra_max, dec_min, ra_max, dec_max, ra_min, dec_max]
    polygon = ", ".join(f"{value:.7f}" for value in corners)
    return f"q3c_poly_query({ra_column}, {dec_column}, ARRAY[{polygon}])"


def sql_identifier(name: str) -> str:
    """Return a safe lower-case SQL identifier built from an arbitrary name."""
    identifier = re.sub(r"[^a-z0-9_]", "_", name.lower()).strip("_")
    return identifier if identifier[:1].isalpha() else f"t_{identifier}"


def one_line(sql: str, width: int = 90) -> str:
    text = " ".join(sql.split())
    return text if len(text) <= width else text[: width - 3] + "..."
