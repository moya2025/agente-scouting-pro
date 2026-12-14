# P0 — Local bootstrap (partial)
No Claude dependency. Python 3.12. Run from repository root:
```powershell
python scouting_runtime.py doctor
python -m unittest discover -s tests -p "test_*.py" -v
python scouting_runtime.py import-model D:\Models\model.gguf --workspace D:\PrivateScout --license "verified model license"
python scouting_runtime.py filter-minutes D:\PrivateScout\players.csv --minimum 900
python scouting_runtime.py chat "Que jugadores tienen al menos 900 minutos?" --csv D:\PrivateScout\players.csv --model D:\Models\model.gguf --binary D:\Tools\llama-cli.exe
```
CSV schema player,minutes. The last command requires a trusted compatible llama-cli build and genuine GGUF. No download or cloud fallback. CPU only in this initial adapter. The caller must enforce OS network denial; the CLI does not implement a sandbox. Import verifies magic/hash, not actual compatibility or license. The restricted grammar permits only one tool; free conversation, ambiguity handling, GPU diagnosis, model comparison, streaming and cancellation UI are pending. Do not treat synthetic GGUF test as inference.
Course modules 0–1: manual learner runs the fixture filter; technical learner inspects typed call validation and rejects an unregistered tool; local AI learner runs the real chat test with a verified model and records model hash, latency, output and network isolation. Compare result independently. No claim of passing local inference until executed.
Status: P0 PARTIAL; P1–P9 not closed. Baseline PR #1–#3 lack CI evidence; PR #4 remains open; no merge.
