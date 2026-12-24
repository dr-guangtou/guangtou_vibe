# DESI DR1 and Legacy Surveys on Data Lab

Facts checked on 2026-10-25/26 (**verified**) or taken from the DESI database documentation
([data.desi.lbl.gov/doc/access/database](https://data.desi.lbl.gov/doc/access/database/)).
Counts in the COSMOS box refer to a 1.4 x 1.4 deg square (1.96 deg^2) centred on
RA 150.119167, Dec 2.205833.

## `desi_dr1` tables

| Table | Rows (tbl_stat) | Use |
|---|---|---|
| `zpix` | 23.1 M | redshifts from HEALPix coadds; the main redshift table |
| `ztile` | 24.9 M | per-tile coadds |
| `photometry` | 76.0 M | LS DR9 Tractor photometry for every TARGETID |
| `target`, `fiberassign`, `potential` | 151 M, 25 M, 168 M | targeting and fibre assignment |
| `tile`, `exposure`, `frame` | small | observing metadata |
| `stellar_mass_emline` | 14.7 M | VAC: CIGALE + STARLIGHT fits and 35 emission lines |
| `emfit` | 7.4 M | VAC: emission lines, z <= 0.45 |
| `agngal` | 18.0 M | VAC: AGN/galaxy diagnostics |
| `mws` | 6.4 M | VAC: Milky Way Survey |
| `x1p5__zpix__{allwise__source, gaia_dr3__gaia_source, nsc_dr2__object, sdss_dr17__specobj, unwise_dr1__object}` | | pre-computed 1.5 arcsec crossmatches, keyed by `zpix.id` |

### `zpix`

- One row per (`targetid`, `survey`, `program`); `id` is a NUMERIC(39,0) key built from the
  three. `zcat_primary` marks one row per TARGETID. Good redshifts: `zcat_primary AND zwarn = 0`.
- `survey` in {cmx, sv1, sv2, sv3, special, main}, `program` in {dark, bright, backup, other},
  `spectype` in {GALAXY, QSO, STAR}. **(verified)** lower case in both `zpix` and the VAC,
  although the VAC column description says upper case.
- **(verified)** No `target_ra`/`target_dec`: only `mean_fiber_ra`/`mean_fiber_dec`, which can
  be 75 arcsec from the target (a COSMOS `special/other` spectrum). For positions join
  `photometry ON targetid` and use `p.ra, p.dec`.
- Targeting bitmasks (`desi_target`, `bgs_target`, `sv3_desi_target`, ...) are copied in.
- Indexed: `targetid`, `id`, `z`, `zwarn`, `spectype`, `survey`, `program`, `healpix`,
  `mean_fiber_ra/dec`, `random_id`, `desiname`, and a few more (`datalab_describe.py
  desi_dr1.zpix`).

### `photometry`

- **(verified)** `photometry.ls_id` equals `ls_dr9.tractor.ls_id` for every target with
  `release > 0` (24 661 of 24 661 in COSMOS). `release = 0` marks targets without Legacy
  Surveys photometry (892 in COSMOS, mostly secondary programs).
- **(verified)** One LS object can carry several TARGETIDs (different surveys/programs,
  secondary IDs, the backup/Gaia range `targetid >= 2^61`), each with its own primary
  spectrum: 2 675 of 23 669 matched COSMOS objects have two or three. Their redshifts agree
  (median |dz| = 1e-5) but 30 differ by more than 0.01, so a one-row-per-object catalogue needs
  a rule (the COSMOS build keeps ZWARN == 0 first, then the highest TSNR2_LRG).

### `stellar_mass_emline`

- SPECTYPE == GALAXY and ZWARN == 0 only. **(verified)** Unique per (`targetid`, `survey`,
  `program`), like `zpix`, and it includes non-primary spectra (5 205 of 25 257 COSMOS rows),
  so join on all three columns.
- `target_ra`/`target_dec` (indexed); CIGALE `mass_cg`, `sfr_cg` (linear M_sun, M_sun/yr),
  `age_cg`, `tau_cg`, `av_cg`, `z_cg`; STARLIGHT `massini_sl`, `masscor_sl`, `age_sl`, `z_sl`,
  `av_sl`, `v0_sl`, `vd_sl`, the 45-element array `xj_sl`; `dn4000`; 35 emission lines from
  Mg II 2796 to [S III] 9533, each with `_center`, `_flux`, `_sigma`, `_cont`, `_ew` and errors
  (428 columns in all).

## Legacy Surveys

| Schema | What it is | ID column | Rows |
|---|---|---|---|
| `ls_dr9` | DESI targeting release (DECaLS + BASS/MzLS) | `ls_id` | 2.0 B |
| `ls_dr10` | DR10-South DECam (adds the i band) + DR9-North | `ls_id` | 3.1 B |
| `ls_dr11` | more DECam imaging in the south | `ls_id_dr11` | 3.9 B |

- `tractor_n` / `tractor_s` split DR9 and DR11 by hemisphere; `ls_dr10.tractor_s` is the
  DECam-only part of DR10.
- Each release has pre-computed `x1p5__tractor__*` crossmatches with AllWISE, Gaia DR3,
  NSC DR2, SDSS DR17 specObj and unWISE (check `id1`/`id2` with `datalab_describe.py`).
- **(verified)** IDs encode release, brickid and objid, and the release code differs (9010,
  10000, 11010 in COSMOS), so **IDs do not carry over between releases**; match by position.
  DESI targets match DR10 / DR11 within 1 arcsec for 99.7 / 99.9 per cent.
- **(verified)** All COSMOS rows have `brick_primary = 1`.
- **(verified)** COSMOS box sources: DR9 170 373, DR10 552 055 (includes the deep DECam
  COSMOS imaging), DR11 243 889 (why fewer than DR10 is not understood).
- `photo_z` tables (DR9, DR10) are keyed by `ls_id`.

## Recommended joins

| Goal | Join |
|---|---|
| DESI redshift for an LS DR9 object | `ls_dr9.tractor.ls_id = photometry.ls_id`, `photometry.targetid = zpix.targetid AND zpix.zcat_primary` |
| DESI redshift for DR10/DR11 | positional nearest neighbour from `photometry.ra/dec` (LATERAL recipe) |
| VAC values for a spectrum | `ON s.targetid = z.targetid AND s.survey = z.survey AND s.program = z.program` |
| Gaia / AllWISE / unWISE / SDSS for a DESI spectrum | `x1p5__zpix__...` with `x.id1 = zpix.id` |

## Acknowledgments

Astro Data Lab (Fitzpatrick et al. 2014; Nikutta et al. 2020; the text is in the DESI DR1
notebook in `astro-datalab/notebooks-latest`), DESI DR1
([data.desi.lbl.gov/doc/acknowledgments](https://data.desi.lbl.gov/doc/acknowledgments/)),
Legacy Surveys ([legacysurvey.org/acknowledgment](https://www.legacysurvey.org/acknowledgment/)).
