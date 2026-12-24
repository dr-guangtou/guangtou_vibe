# Astro Data Lab client: quick reference

Measured with `astro-datalab` 2.24.0 (the latest on PyPI, `requires_python <3.12`) on
2026-10-25/26. **(verified)** marks behaviour run against the live service; the rest is from
the client docstrings and the official notebooks
([astro-datalab/notebooks-latest](https://github.com/astro-datalab/notebooks-latest)).

## Install

```bash
uv init --python 3.11 my_project && cd my_project && uv add astro-datalab   # a project
uv run scripts/datalab_query.py "SELECT 1"                                   # or the skill scripts (PEP 723)
```

The client pins numpy < 1.26.4, pandas < 2.2, astropy < 5.4, scipy < 1.12 and needs `pycurl`.
Keep it in its own environment rather than in a modern one. Without the client (Python 3.12+),
use TAP with `pyvo` (ADQL, see the end of this file).

## authClient

| Call | Notes |
|---|---|
| `authClient.login(user, password)` | returns the token, or an **error string** on failure (no exception) **(verified)** |
| `authClient.isValidToken(token)` | check the login result with this |
| `authClient.isTokenLoggedIn(token)` | whether a cached token is still live |
| `authClient.whoAmI()` | current user name |
| `authClient.logout(token)` | invalidates the token on the server **(verified)** |

**(verified)** `login` writes `~/.datalab/dl.conf` and `~/.datalab/id_token.<user>` with mode
644, token in plain text. `chmod 600 ~/.datalab/*` and never print them. Every later
`queryClient` call in any process picks the token up via `dl.Util.def_token`. Without a cached
token the anonymous token `anonymous.0.0.anon_access` is used.

## queryClient.query

```python
queryClient.query(
    sql=None,
    adql=None,
    fmt="csv",
    out=None,
    async_=False,
    drop=False,
    timeout=300,
    wait=False,
    poll=1,
    token=None,
)
```

- `sql=` is the PostgreSQL dialect with Q3C; `adql=` is ADQL. Use `sql=`.
- `fmt`: `csv` (default), `csv-noheader`, `ascii`, `pandas`, `array`, `structarray`, `table`
  (astropy). `fits` and `votable` only when `out=` points at virtual storage.
- `out="mydb://name"` stores the result server-side; `drop=True` replaces an existing table.
- `timeout`: seconds. Sync default 300, maximum 600. Async up to 86 400 (24 h).
- The SQL travels URL-encoded inside a GET request.

### Sync vs async (verified 2026-10-26)

| | Sync | Async (`async_=True, wait=True`) |
|---|---|---|
| Time limit | 600 s | 24 h |
| SQL length | 6 200 encoded characters worked | **502 Bad Gateway** above ~1 030 encoded characters |
| Parser | PostgreSQL | **JSQLParser** (TAP-style) in front of PostgreSQL |
| `::int`, `CAST(...)`, `WITH`, window functions, `LATERAL`, `ILIKE`, `IS TRUE`, `col = true`, `col = 't'`, bare boolean column | work | **fail** |
| `col = 'true'` for booleans, `DISTINCT ON`, `GROUP BY`, Q3C functions in `WHERE`, `FROM mydb://name` | work | work |
| Function call inside `ORDER BY` | works | fails (order by a column alias instead) |
| Error reporting | raises `queryClientError` | **returns the error text as the result** (`fmt="pandas"` gives an empty DataFrame whose column name is the error) |
| Overhead on a tiny query | ~1 s | 3 to 14 s (polling) |

**(verified)** A Q3C join of a 28-row MyDB upload against `ls_dr9.tractor` took 0.9 s sync; the
same query async was still `EXECUTING` after 15 minutes and was aborted. After
`queryClient.abort(job_id)` returned `OK` (status `ABORTED`), `mydb_drop` on the uploaded table
blocked for about 20 minutes and then returned `OK` while `mydb_list()` still showed the table,
and a new `mydb_import(..., drop=True)` to the same name hung. The server-side query apparently
kept running and holding the table. Give every upload a unique name (the crossmatch script
appends a timestamp) and avoid async on MyDB joins.

Rule: write everything for sync. Use async only for a plain, short SELECT that needs more
than 600 s, typically `SELECT * FROM mydb://staged` after building `staged` in sync steps.

### Async job control

```python
job_id = queryClient.query(sql=..., async_=True)  # no wait: returns the job ID
queryClient.status(job_id)  # QUEUED / EXECUTING / COMPLETED / ERROR
queryClient.results(job_id)  # result text
queryClient.error(job_id)
queryClient.abort(job_id)
queryClient.jobs(format="text", status="all")  # last 30 days
```

## MyDB (personal Postgres schema; needs a registered login)

| Call | Notes |
|---|---|
| `query(sql=..., out="mydb://t", drop=True)` | store a query result **(verified)** |
| `SELECT ... FROM mydb://t` | read it back in SQL, sync or async **(verified)** |
| `mydb_list()` | names separated by newlines, or the string `'No tables'` **(verified)** |
| `mydb_drop("t")` | returns `'OK'` **(verified)** |
| `mydb_import("t", dataframe_or_csv, drop=True)` | upload; 28 rows in 2.3 s **(verified)** |
| `mydb_index("t", q3c="ra,dec", cluster=True)` | Q3C index, 1.0 s for 28 rows **(verified)**; `mydb_index("t", "col")` for a column |
| `mydb_create`, `mydb_insert`, `mydb_rename`, `mydb_truncate` | exist; not exercised here |

- The MyDB functions **return error strings instead of raising**; compare the result with
  `'OK'`.
- **(verified)** Anonymous `query(..., out="mydb://x")` still returns `'OK'`, while
  `mydb_list` answers `Error: The provided security token is invalid.` Do not trust the `'OK'`;
  check `mydb_list()`.
- Upload IDs larger than 2^53 as strings or as exact integers (not floats).

## Metadata

```sql
SELECT schema_name, description FROM tap_schema.schemas;                 -- 93 schemas (2026-10-26)
SELECT table_name, description FROM tap_schema.tables WHERE schema_name = 'desi_dr1';
SELECT column_name, datatype, indexed, unit, description
FROM tap_schema.columns WHERE table_name = 'desi_dr1.zpix';              -- no column_index column
SELECT schema, tbl_name, nrows FROM tbl_stat WHERE schema = 'desi_dr1';  -- planner estimates
```

`queryClient.schema()` and `queryClient.list()` are deprecated. `indexed = 1` marks the columns
worth filtering on (bold in the web Data Explorer).

## Reading results

- **(verified)** `fmt="pandas"` returns Postgres booleans as the strings `'t'`/`'f'`, so
  `.sum()` concatenates them.
- **(verified)** `fmt="pandas"` turns an integer column containing NULL into float64; IDs
  above 2^53 (DESI TARGETID, Legacy Surveys `ls_id`, Gaia `source_id`) silently lose digits.
  Read `fmt="csv"` with `pd.read_csv(io.StringIO(text), dtype_backend="numpy_nullable")`
  (exact, verified with 2^60 + 1), or `COALESCE(id, -1)` in SQL.
- **(verified)** astropy 5.3: `Table.from_pandas` cannot write nullable pandas columns to FITS,
  and `Table.to_pandas()` on a masked int64 column loses digits (2^60 + 1 came back as 2^60).
  `scripts/datalab_helpers.py::dataframe_to_table` builds the columns by hand; on reading, use
  `table["id"].filled(-1)` before `to_pandas()`.
- A SQL error in sync mode raises `dl.queryClient.queryClientError` (message starts with
  `Error:`); an empty result is an empty DataFrame with the right columns **(verified)**.

## TAP (no client needed)

`https://datalab.noirlab.edu/tap` serves the same tables through IVOA TAP to any client
(`pyvo`, TOPCAT), anonymously and on any Python version. **(verified 2026-10-26, pyvo on
Python 3.13)**:

```python
import pyvo

service = pyvo.dal.TAPService("https://datalab.noirlab.edu/tap")
table = service.search(
    "SELECT COUNT(*) AS n FROM desi_dr1.zpix "
    "WHERE q3c_radial_query(mean_fiber_ra, mean_fiber_dec, 150.1, 2.2, 0.02) = 'true' "
    "AND zcat_primary = 'true'"
).to_table()  # 13, the same as the sync queryClient count
```

| Construct through TAP | Result |
|---|---|
| `SELECT TOP 3 ...` | works |
| `q3c_radial_query(...) = 'true'`, booleans as `col = 'true'` | works |
| bare `WHERE q3c_radial_query(...)` | parse error (JSQLParser) |
| ADQL `1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE(...))` | fails: `function point(...) does not exist` |
| `ra BETWEEN ... AND dec BETWEEN ...` | works |

The TAP parser appears to be the same strict one used by async `queryClient` jobs, so the
async limitations above apply (no casts, CTEs, window functions, LATERAL).
