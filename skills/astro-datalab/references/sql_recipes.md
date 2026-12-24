# SQL recipes for Astro Data Lab

PostgreSQL dialect with Q3C, run through `queryClient.query(sql=...)` in **sync** mode unless
noted. Every recipe here ran on 2026-10-25/26; times are for that run. All radii are in
**degrees**.

## Q3C functions

| Function | Meaning |
|---|---|
| `q3c_radial_query(ra, dec, ra0, dec0, radius)` | cone search |
| `q3c_poly_query(ra, dec, ARRAY[ra1, dec1, ra2, dec2, ...])` | polygon or box |
| `q3c_join(ra_small, dec_small, ra_big, dec_big, radius)` | all pairs within a radius |
| `q3c_dist(ra1, dec1, ra2, dec2)` | separation in degrees |

In `q3c_join` put the small table first and the big indexed table second.

## Cone, box, counts

```sql
-- cone: DESI spectra within 0.5 deg (fiber positions)
SELECT spectype, COUNT(*) AS n
FROM desi_dr1.zpix
WHERE q3c_radial_query(mean_fiber_ra, mean_fiber_dec, 150.1, 2.2, 0.5) AND zcat_primary
GROUP BY spectype;                                   -- GALAXY 8871, QSO 338, STAR 1844

-- box through the polygon index (RA width divided by cos(dec) for a square on the sky)
SELECT COUNT(*) FROM ls_dr9.tractor
WHERE q3c_poly_query(ra, dec, ARRAY[149.4186, 1.5058, 150.8197, 1.5058,
                                    150.8197, 2.9058, 149.4186, 2.9058]);   -- 170 373, 2 s
```

The second query covers 1.96 deg^2 of the 2.0-billion-row DR9 table in 2 s.
`datalab_helpers.q3c_box_condition(ra_col, dec_col, ra_min, ra_max, dec_min, dec_max)` builds
the condition.

Async-safe spelling of the first query: `... AND zcat_primary = 'true'` (a bare boolean column
fails async).

## Nearest neighbour

Sync only (`LATERAL` fails async). 2 s for 24 661 DESI targets against LS DR10:

```sql
SELECT p.targetid, m.ls_id, m.sep_arcsec
FROM desi_dr1.photometry AS p
LEFT JOIN LATERAL (
    SELECT t.ls_id, q3c_dist(p.ra, p.dec, t.ra, t.dec) * 3600 AS sep_arcsec
    FROM ls_dr10.tractor AS t
    WHERE q3c_join(p.ra, p.dec, t.ra, t.dec, 1.0 / 3600)
    ORDER BY q3c_dist(p.ra, p.dec, t.ra, t.dec) ASC LIMIT 1
) AS m ON true
WHERE q3c_poly_query(p.ra, p.dec, ARRAY[...]);
```

`LEFT JOIN LATERAL ... ON true` keeps unmatched rows; `CROSS JOIN LATERAL` drops them.
The same result as an inner join without `LATERAL` (what `scripts/datalab_crossmatch.py` runs):

```sql
SELECT DISTINCT ON (u.upload_id) u.upload_id, t.ls_id,
       q3c_dist(u.ra, u.dec, t.ra, t.dec) * 3600 AS match_distance_arcsec
FROM mydb://my_upload AS u
JOIN ls_dr9.tractor AS t ON q3c_join(u.ra, u.dec, t.ra, t.dec, 1.0 / 3600)
ORDER BY u.upload_id, match_distance_arcsec;
```

## Pre-computed crossmatch tables

`<schema>.x1p5__<table1>__<schema2>__<table2>`: one nearest neighbour within 1.5 arcsec,
columns `id1, ra1, dec1, id2, ra2, dec2, distance` (arcsec). `id1`/`id2` are whatever ID column
the table description names: for `zpix` it is `zpix.id` (a NUMERIC(39,0) key built from
targetid, survey and program), **not** `targetid`; joining on `targetid` returns nothing. List them with
`uv run scripts/datalab_describe.py desi_dr1`. `desi_dr1` has `zpix` against AllWISE, Gaia DR3,
NSC DR2, SDSS DR17 specObj and unWISE, but **not** Legacy Surveys (use `desi_dr1.photometry`).

```sql
SELECT z.targetid, z.z, x.id2 AS gaia_source_id, x.distance
FROM desi_dr1.zpix AS z
JOIN desi_dr1.x1p5__zpix__gaia_dr3__gaia_source AS x ON x.id1 = z.id
WHERE q3c_radial_query(z.mean_fiber_ra, z.mean_fiber_dec, 150.1, 2.2, 0.1);   -- 78 rows, 0.9 s
```

Read the `id1`/`id2` descriptions with `datalab_describe.py <crossmatch table>` before using a
new one.

## Crossmatch your own catalog (MyDB)

```python
from dl import queryClient

queryClient.mydb_import("my_upload", dataframe, drop=True)  # 'OK' or an error string
queryClient.mydb_index("my_upload", q3c="ra,dec", cluster=True)  # 'OK'
matched = queryClient.query(sql=NEAREST_NEIGHBOUR_SQL, fmt="csv")  # sync
queryClient.mydb_drop("my_upload")
```

28 sources against LS DR9: 2.3 s upload, 1.0 s index, 0.9 s match; 26 of 26 offset sources
recovered their own `ls_id` and the far-away ones stayed unmatched. Gaia DR3 (`source_id`,
`ra`, `dec`): 8 of 8. `scripts/datalab_crossmatch.py` wraps all of this.

## One row per object: DISTINCT ON + window count

```sql
SELECT DISTINCT ON (p.ls_id) p.ls_id, z.targetid, z.z, z.zwarn,
       COUNT(*) OVER (PARTITION BY p.ls_id) AS n_desi_spectra,
       MAX(z.z) OVER (PARTITION BY p.ls_id) - MIN(z.z) OVER (PARTITION BY p.ls_id) AS desi_z_spread
FROM desi_dr1.photometry AS p
JOIN desi_dr1.zpix AS z ON z.targetid = p.targetid AND z.zcat_primary
WHERE q3c_poly_query(p.ra, p.dec, ARRAY[...]) AND p.release > 0
ORDER BY p.ls_id, (z.zwarn = 0) DESC, z.tsnr2_lrg DESC;
```

The leftmost `ORDER BY` key must equal the `DISTINCT ON` key; the rest decide which row wins.

## Worked example: Legacy Surveys x DESI redshift x stellar mass (COSMOS)

One sync query, 18.5 s, 170 373 rows for the 1.96 deg^2 COSMOS box:

```sql
WITH desi AS (<the DISTINCT ON query above>)
SELECT t.ls_id, t.ra, t.dec, t.type, t.flux_g, t.flux_r, t.flux_z,
       COALESCE(d.targetid, -1) AS targetid, d.z, d.zwarn, d.spectype,
       COALESCE(d.n_desi_spectra, 0) AS n_desi_spectra,
       s.mass_cg, s.sfr_cg, s.dn4000, s.halpha_flux,
       (s.targetid IS NOT NULL)::int AS has_stellar_mass_emline
FROM ls_dr9.tractor AS t
LEFT JOIN desi AS d ON d.ls_id = t.ls_id
LEFT JOIN desi_dr1.stellar_mass_emline AS s
       ON s.targetid = d.targetid AND s.survey = d.survey AND s.program = d.program
WHERE q3c_poly_query(t.ra, t.dec, ARRAY[...]);
```

The full script with all columns and validation lives in the `luandun` repo,
`desi/scripts/build_cosmos_catalog.py` and `desi/scripts/validate_cosmos_catalog.py`.

## Staging a long or slow query

1. Build intermediate tables with sync queries: `query(sql=..., out="mydb://step1", drop=True)`.
2. Join the steps in further sync queries, each under 600 s.
3. Fetch the final table with a short async query if the download itself is slow:
   `SELECT * FROM mydb://final`.

## Other tips (Data Lab documentation)

- Select only the columns you need; filter on indexed columns (`indexed = 1` in
  `tap_schema.columns`); do not wrap an indexed column in a function.
- Drop `ORDER BY` when the order does not matter.
- `random_id` (0 to 100, indexed in many tables) gives reproducible random subsets:
  `WHERE random_id < 1` is about 1 per cent.
- A `LIMIT` on a join limits the output, not the scan. Try a small area first.
