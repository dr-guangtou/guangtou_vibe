---
name: astro-datalab
description: Use when querying NOIRLab Astro Data Lab (datalab.noirlab.edu) - logging in with the astro-datalab Python client, running sync or async SQL with Q3C spatial functions, browsing schemas/tables/columns, saving or uploading tables in MyDB, crossmatching a local catalog against hosted surveys (Legacy Surveys, Gaia, DES, SDSS, unWISE, Euclid, ...), or pulling DESI DR1 redshifts and value-added catalogs (zpix, stellar_mass_emline, emfit). Also use when a Data Lab async query returns 502 Bad Gateway or a JSQLParser error, or when large IDs lose digits in pandas.
category: astronomy
tags: [noirlab, datalab, desi, legacy-surveys, sql, q3c, tap, crossmatch, mydb]
author: Song Huang
date: 2026-10-26
version: 1.0.0
requirements:
  - Python 3.11 (astro-datalab 2.24.0 requires < 3.12)
  - astro-datalab>=2.24 (pulls numpy < 1.26.4, pandas < 2.2, astropy < 5.4, pycurl)
  - uv (the scripts carry PEP 723 headers)
---

# Astro Data Lab

Verified against the live service on 2026-10-25/26 with `astro-datalab` 2.24.0, the latest
release on PyPI. Items marked **(verified)** in `references/` were run; re-check anything else
before relying on it.

## Overview

Data Lab hosts 93 database schemas (2026-10-26) in PostgreSQL with the Q3C spatial index:
`desi_dr1`, `desi_edr`, `ls_dr8`-`ls_dr11`, `gaia_dr1`-`gaia_dr3`, `sdss_dr8`/`dr12`/`dr16`/`dr17`,
`des_dr1`/`des_dr2`, `delve_dr1`-`dr3`, `euclid_q1`, `allwise`, `catwise2020`, `unwise_dr1`,
`nsc_dr2`, `smash_dr2`, `splus_dr4`, `vhs_dr5`, `ukidss_dr11plus`, `skymapper_dr4`, `sga2020`,
and more. Run `scripts/datalab_describe.py` for the live list.

| Route | When |
|---|---|
| `astro-datalab` client (`from dl import authClient, queryClient`) | default; full PostgreSQL in sync mode, MyDB |
| TAP `https://datalab.noirlab.edu/tap` (pyvo, TOPCAT) | any Python version, no login; strict parser |
| Web portal (Data Explorer, query form), hosted JupyterLab | browsing; notebooks next to the data |

## Setup and login

```bash
export ASTRO_DATALAB_USER=... ASTRO_DATALAB_PASS=...      # registered account (for MyDB)
uv run scripts/datalab_query.py "SELECT 1 AS ok"           # builds a Python 3.11 env on first use
```

For your own project: `uv init --python 3.11 && uv add astro-datalab`. Keep it separate from
modern environments because of the pinned numpy/pandas/astropy.

- Anonymous access is enough for SELECT on public tables **(verified)**. MyDB needs a login.
- `authClient.login(user, password)` returns the token or an **error string**; check with
  `authClient.isValidToken`. The token is cached in plain text in `~/.datalab/` (mode 644) and
  reused by every later process. `chmod 600 ~/.datalab/*`, and **never print `dl.conf` or
  `id_token.*`**; if a token leaks, `authClient.logout(token)` revokes it.
- `scripts/datalab_helpers.py::login_from_environment()` logs in only when the cached token is
  invalid, and tightens the file permissions.

## Running queries

```python
from dl import queryClient

text = queryClient.query(sql="SELECT ...", fmt="csv", timeout=600)  # sync, <= 600 s
df = datalab_helpers.run_query(sql)  # sync, nullable dtypes, exact big IDs
df = datalab_helpers.run_async_query(sql)  # async, <= 24 h, plain SELECT only
datalab_helpers.save_query_to_mydb(sql, "step1")  # server-side result, mydb://step1
```

**Sync is the default.** Async (`async_=True`) differs in ways that are easy to miss (verified
2026-10-26):

1. SQL longer than ~1030 URL-encoded characters fails with `502 Bad Gateway` (the client sends
   SQL in a GET URL; sync took 6 200 characters).
2. A stricter parser (JSQLParser) rejects `::` casts, `CAST()`, `WITH`, window functions,
   `LATERAL`, `ILIKE`, functions in `ORDER BY`, and booleans written as a bare column, `= true`
   or `= 't'`. Write booleans as `col = 'true'`. `DISTINCT ON`, `GROUP BY` and Q3C in `WHERE`
   work.
3. Errors come back as the result text, not as an exception (`fmt="pandas"` returns an empty
   DataFrame whose column name is the error). `run_async_query` checks for this.
4. A Q3C join with a MyDB upload ran 0.9 s sync but did not finish in 15 min async. After
   `abort`, the server query kept holding the upload: `mydb_drop` and re-uploads to that name
   hung. Use unique MyDB table names.

For a complex query that needs more than 600 s, build it in sync steps into MyDB
(`out="mydb://step"`), then fetch `SELECT * FROM mydb://final` async. TAP shares the strict
parser; there, write Q3C as `q3c_radial_query(...) = 'true'`.

## Spatial SQL (Q3C, radii in degrees)

```sql
WHERE q3c_radial_query(ra, dec, 150.1, 2.2, 0.5)                    -- cone
WHERE q3c_poly_query(ra, dec, ARRAY[ra1, dec1, ra2, dec2, ...])      -- polygon / box
JOIN big AS t ON q3c_join(s.ra, s.dec, t.ra, t.dec, 1.0 / 3600)      -- pairs; small table first
q3c_dist(ra1, dec1, ra2, dec2) * 3600                                -- arcsec
```

Nearest neighbour: `LEFT JOIN LATERAL (... ORDER BY q3c_dist(...) LIMIT 1) AS m ON true`, or
`DISTINCT ON (source_id) ... ORDER BY source_id, distance`. Many surveys have pre-computed
1.5 arcsec crossmatch tables `x1p5__<table>__<schema>__<table>`; their `id1`/`id2` columns
follow the table description (for `desi_dr1.zpix` that is `zpix.id`, not `targetid`).
Recipes: `references/sql_recipes.md`.

## Discovering tables and columns

```bash
uv run scripts/datalab_describe.py                          # 93 schemas
uv run scripts/datalab_describe.py desi_dr1                 # tables, row counts, descriptions
uv run scripts/datalab_describe.py desi_dr1.zpix            # columns, types, indexed flags
uv run scripts/datalab_describe.py desi_dr1 --search mass   # search names and descriptions
```

Filter on indexed columns, select only needed columns, and test on a small area (a 0.1 deg
patch) before the full query; a grouped count over 2 deg^2 of the 2-billion-row LS DR9 table
takes about 2 s.

## Crossmatching a local catalog

```bash
uv run scripts/datalab_crossmatch.py targets.csv --table ls_dr9.tractor \
    --columns ls_id,type,flux_g,flux_r,flux_z --radius 1.0 --output targets_ls.fits
```

Uploads ra/dec to MyDB, adds a Q3C index, takes the nearest match within the radius, joins it
back onto every input row and drops the upload (28 sources: about 5 s end to end).

## Reading results without losing information

| Problem (all verified) | Fix |
|---|---|
| `fmt="pandas"` gives booleans as `'t'`/`'f'` strings | `col::int` in SQL, or `run_query` (maps them) |
| NULL in an integer column turns it into float64; IDs > 2^53 (TARGETID, `ls_id`, Gaia `source_id`) lose digits | `fmt="csv"` + `pd.read_csv(..., dtype_backend="numpy_nullable")` (`run_query`), or `COALESCE(id, -1)` |
| astropy 5.3 cannot write nullable pandas columns to FITS | `datalab_helpers.save_table` / `dataframe_to_table` |
| `Table.to_pandas()` on a masked int64 column loses digits | `table["id"].filled(-1)` first |
| MyDB functions return error strings, never raise | compare the return value with `'OK'` |
| anonymous `out="mydb://x"` returns `'OK'` but nothing usable | log in; confirm with `mydb_list()` |

## DESI DR1 and Legacy Surveys essentials

- `desi_dr1.zpix`: one row per (targetid, survey, program); good redshifts are
  `zcat_primary AND zwarn = 0`; positions are fibre positions (up to 75 arcsec off), so take
  target positions from `desi_dr1.photometry`.
- `desi_dr1.photometry.ls_id` equals `ls_dr9.tractor.ls_id` exactly; DR10/DR11 IDs differ and
  need a positional match.
- One LS object can have several TARGETIDs (11 per cent in COSMOS); decide which spectrum to
  keep and assert uniqueness after the join.
- `stellar_mass_emline` (galaxies with ZWARN == 0) joins on all of targetid, survey, program;
  `survey`/`program` values are lower case.

Details, counts and join keys: `references/desi_dr1_and_legacy_surveys.md`.

## Files

- `scripts/datalab_helpers.py` - login, sync/async/MyDB query helpers with the checks above,
  safe CSV parsing, FITS/CSV/ECSV writing, MyDB upload/drop, Q3C box condition.
- `scripts/datalab_query.py` - run SQL from the command line or a file; `--async`, `--mydb`,
  `--output`.
- `scripts/datalab_describe.py` - schemas, tables with row counts, columns, column search.
- `scripts/datalab_crossmatch.py` - nearest-neighbour crossmatch of a local CSV/FITS catalog.
- `references/api_quick_reference.md` - client calls, sync vs async table, MyDB, metadata, TAP.
- `references/sql_recipes.md` - cone/box/count, nearest neighbour, pre-computed crossmatches,
  deduplication, the COSMOS LS x DESI x stellar-mass query, staging.
- `references/desi_dr1_and_legacy_surveys.md` - table facts, keys, verified counts,
  acknowledgments.

Origin: the `luandun` repository, `desi/` sandbox (`docs/datalab_guide.md` and the COSMOS
catalog scripts).
