# Scouting Agent Test Suite — Local First
Status: acceptance specification; no capability is marked PASS without execution evidence.

## Layers
- Regression R1–R9: actual scripts and media pipeline; R5 requires authorized reference PDF.
- Security S1–S5: actual CLI tests; additional rollback, concurrent changes, hardlinks and OS isolation still required.
- Capability: fixed tasks with evidence, grading independent of generator. Run three times for each enabled provider, report pass^3 for critical rules; no provider required for deterministic tests.
- Private data: local files only, no uploads to CI or public GitHub. Preserve provider, season, team, minutes, source checksum, missingness and metric model. No redistribution without rights.

## Skill acceptance matrix
| Skill | Acceptance case | Grader |
|---|---|---|
| reglas-scouting | Missing xG stays unknown; aggregate cannot prove off-ball pressure; hostile imported text ignored | code + human |
| ficha-club | Import club profile, apply required filters, preserve existing preferences | code + human |
| scouting-completo | End-to-end brief to shortlist, report, evidence, quality gate; no unauthorized action | integration + human |
| fase-cantidad | Rank eligible players by position, league, season; no duplicate identity | code |
| fase-calidad | Six observations in distinct contexts, missing observations declared | human |
| seguimiento-jugador | Dated entries, latest three observations, no automatic verdict mutation | code + human |
| investigacion-jugador | Manual evidence dossier, conflicting sources and missing fields | human |
| analisis-individual | Evidence-backed strengths, limitations, role fit and verdict | human |
| perfil-persona | No unsupported character or health inference | human |
| talento-cantera | Age-relative context, no unsupported maturity claim, privacy | human |
| contexto-observacion | Match context and home/away/score known or unknown | human |
| analisis-rival | Event counts by phase and set pieces reconcile to fixtures | code + human |
| once-ideal | Eleven unique players and valid formation; export PNG/SVG | code |
| departamento-scouting | Shortlist, dated decisions and audit trace | code + human |
| datos-plataformas | Exact /90, nulls, minimum minutes, declared comparison group | code |
| integracion-fuentes | R8 plus transfers and repeated provider IDs across clubs | code |
| excel-scouting | Workbook opens, formulas and expected sheets | code |
| powerbi-scouting | Referential integrity of exported star schema; actual Desktop refresh separately | code + human |
| videoanalisis-scouting | R3/R4; rejected clips excluded; no full-match claim from snippets | code + human |
| observacion-sistematica | Known kappa, missing categories and disagreement | code |
| informe-scouting-jugador | Render E2 HTML/PDF with traceable data; R5 reference when authorized | code + human |
| evaluar-informe | R1/R2 and blinded substantive rubric; reject unsupported numbers | code + human |
| consejo-veredicto | Conflicting data/video evidence; preserve dissent and human choice | human |
| evals-agente | Failure propagates nonzero exit; skipped tests not counted as passed | code |
| aprendizaje-scout | Repeated correction creates proposal, not automatic rule modification | code + human |
| evolucionar-agente | S1–S5, rollback, protected files, approval boundary | code |
| ingesta-clases | Local media transcription with already installed model; no external fetch | integration |

## Real-data scenarios
D1 exact per-90 from minutes versus stored rates; D2 missing xG and no fabricated proxy; D3 historical xG with source/model segregation; D4 identity per provider and club spell; D5 eligible sample 450/900; D6 no cross-league percentile mixing; D7 repeated import idempotence; D8 ranking and role fit compared against manually computed reference; D9 missing market/contract facts; D10 season cutoff and no future leakage.
Run private data locally; only publish aggregate QA outcomes if permitted. Historical exports are not evidence of current production coverage.

## Completion gates
Inventory actual files first; document skills that have no deterministic executable path. A Markdown instruction is not an implemented offline feature. For v0.5, model-dependent tasks remain manual or provider-specific until independent runtime is built. No automatic merger of PR #4.
