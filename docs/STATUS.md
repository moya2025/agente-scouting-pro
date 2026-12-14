# Implementation status — 2026-12-14
All phases have initial code in stacked draft PRs. None meets the complete master-plan acceptance gate. Do not merge automatically.
| Phase | PR | Executable slice | Remaining gate |
|---|---|---|---|
| P0 | #5 | GGUF import, one typed tool, llama-cli CPU adapter | real model inference, OS isolation, conversation, hardware metrics |
| P1 | #6 | ordered bounded DAG and SQLite audit | general tool registry, model planner, approvals, resource sandbox, recovery |
| P2 | #7 | actual inventory scanner | migrate each skill and specialist, capability tests |
| P3 | #8 | FTS5 evidence store | embeddings, retrieval evaluation, document ingestion and integration |
| P4 | #9 | CSV/TSV/JSON/JSONL snapshots and cohort rankings | full adapters, semantics, identity, tactics, advanced statistics |
| P5 | #10 | FFmpeg probe and clip export | visual inference, tracking, calibration, PTS and ground truth |
| P6 | #11 | report JSON and safe HTML | professional editor, graphs, overlays, PDF and E2E |
| P7 | #12 | corrections and whisper-cli adapter | real transcription, microphone, learning integration |
| P8 | #13 | SQLite backup and integrity checks | restore, complete bundle, launcher, clean offline installation |
| P9 | #14 | default-deny approval contract | authenticated approval boundary, transport, optional provider adapters |
## Course labs and user guide (initial additions)
From repository root on the last branch, Python 3.12:
- Modules 0–1: `python scouting_runtime.py doctor`; follow P0_LOCAL_BOOTSTRAP.md.
- Module 5: `python -m unittest discover -s tests -p test_p1.py -v`; inspect permitted plan and audit.
- Modules 2/5/9: `python local_skills.py`; distinguish knowledge from executable tool and validation.
- Module 6: `python -m unittest discover -s tests -p test_p3.py -v`; evidence scope and source hash.
- Modules 3/4/7/8: `python -m unittest discover -s tests -p test_p4.py -v`; null vs zero, comparable cohort, exact per90.
- Modules 10/11: install ffmpeg/ffprobe with libx264 and run `python -m unittest discover -s tests -p test_p5.py -v`; test must not be skipped for media acceptance.
- Modules 12–14: `python -m unittest discover -s tests -p test_p6.py -v`; fact vs interpretation, safe HTML.
- Module 15: `python -m unittest discover -s tests -p test_p7.py -v`; correction approval.
- Module 16: `python -m unittest discover -s tests -p test_p8.py -v` and `python -m unittest discover -s tests -p test_p9.py -v`; backup and external request denial.
- Module 17: full integrated offline project not available yet.
Course source captures, SRT and private datasets/videos not published. Only synthetic tests committed. No inference or external request certified. Existing manuals remain applicable to legacy mode; new slices are Python APIs, not a finished application.
