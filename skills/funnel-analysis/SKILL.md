---
name: funnel-analysis
description: Refresh Emily's venture pipeline funnel from Google Calendar and report it. Use when the user says /funnel-analysis or /funnel, "refresh my funnel", "update my pipeline funnel", "rerun the funnel analysis", or asks for current funnel stats/conversion rates. Also handles ingesting her manual edits from the workbook ("ingest my funnel edits", "I made edits in the spreadsheet").
---

# Pipeline Funnel Refresh

The pipeline lives at `~/Desktop/projects/pipeline-funnel-analysis` (private repo
`emilyprimary/pipeline-funnel-analysis`). It rebuilds Emily's personal venture
funnel (trailing 36 months, dynamic window) from her Google Calendar.

## To refresh

```bash
cd ~/Desktop/projects/pipeline-funnel-analysis && uv run scripts/refresh.py
```

(`--cached` skips the calendar re-pull.) Then:
1. Report the funnel line (First meeting → Second meeting → Deep diligence → IC
   → Term sheet → Won), win/lost/passed counts, and cadence.
2. Report the NEEDS REVIEW line the script prints (new unresolved pitch
   meetings, "First Last NewCo" entries, low-confidence names). Offer to
   research new unknowns via Affinity person lookup (email → person → company)
   and web search — never guess; wrong mappings are worse than nulls.
3. Open `output/funnel.html` for her; the workbook is
   `output/pipeline_funnel_analysis.xlsx`.
4. Commit and push the refreshed state.

## Her edit loop

She types corrections in the workbook's YELLOW columns (Company Ledger stage/
status/name fixes; Exceptions and Affinity Review tabs), then:

```bash
uv run scripts/ingest_edits.py
```

This persists everything to `overrides/` (permanent across refreshes) and
rebuilds outputs.

## Rules that must not regress (full list in workbook Methodology tab + README)

- Calendar is the sole authority for stages; Affinity/web only ADD names and
  passes, never remove or demote her deals (Affinity "Owners" and person-company
  associations are unreliable — often colleagues' deals / past employers).
- Personal funnel = yellow-originated (color-5 pitch she ran) only. Orange
  (color-6) calls usually carry the REFERENCE's domain, not the deal's.
- Deep diligence = 2+ founder meetings + a mapped orange call, dated by the call.
- Passes are never inferred from silence — only user- or CRM-attested.
- Naming: user rename → domain-derived → "First Last NewCo".
- Never rerun web/Affinity enrichment automatically; caches in `cache/` are
  reused. New unknowns go to the review report.

If the Google token fails to refresh, the OAuth files are `token.json` /
`credentials.json` in the project root (Calendar read-only). Note: this
Workspace blocks NEW Google scopes (Gmail/Drive consents 401) — don't retry
those; deliver locally.
