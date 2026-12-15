---
name: football-source-intelligence
description: Select and import authorized football evidence, profile data and recommend analyses and reports without requiring cloud AI.
---
# Football source intelligence
Read knowledge/football_sources.json before selecting a source. The registry is a catalog, not proof of working adapters or permission. Default to existing local snapshots and licensed user exports. Never scrape restricted sources, infer permission from a Python library, or send data to a model if terms forbid it. External requests require explicit approval, endpoint scope and budget. Keep credentials outside snapshots and logs.
## Workflow
1. Define decision, competition, season, entity, role and minimum evidence.
2. Select sources by granularity: results, player aggregates, events, tracking, market or editorial. Prefer authorized files. Explain missing coverage.
3. Save immutable raw snapshot with provider, retrieval date, competition/season, license, checksum and source revision.
4. Profile variables; distinguish null/zero, totals/rates, denominator, percentage scale, coordinates, period and metric model. Ask human to resolve ambiguous mapping or identity.
5. Normalize to separate aggregate/event/tracking tables; link stable player, team, match and club spell IDs; never merge incompatible xG models.
6. Explore distributions, missingness, outliers, cohort percentiles, exact per90, uncertainty and redundancy. Propose hypotheses, not conclusions from unexplained correlations.
7. Generate reproducible reports: need and methodology; population and sample; data quality; charts with source and units; findings; counterevidence; video review; recommendations and follow-up. Distinguish observed, calculated and inferred.
## Analysis selection
- Results: form, home/away, goal difference, team trends, time-split prediction baseline.
- Player aggregate: comparable position/season/league cohorts, per90, shortlist, role fit, longitudinal development.
- Shots: xG calibration, shot map, goals minus xG; compare only same model.
- Events: passing networks, progression, xT/VAEP with validated model and adequate event context.
- Tracking: spatial occupation, team width/length, pitch control with calibrated coordinates and time; distinguish observed from extrapolated.
- Market: contract and valuation date, estimation uncertainty, no invented fees.
## Tools
Existing local_data.ingest and rank for supported flat formats; existing normalization and integration scripts for supported exports. statsbombpy, Kloppy, socceraction, DuckDB, mplsoccer and scikit-learn are candidates requiring dependency/license and execution checks. No unrestricted shell or SQL. No claimed automatic download until an adapter is tested.
