# Muestras para trabajar sin internet

Copias pequeñas con el mismo formato que cada fuente, con equipos y jugadores **ficticios**. Sirven para:

- la regresión del agente (R10–R12), que no sale a internet;
- el laboratorio del curso cuando no hay conexión: `python servidor_muestras.py` las sirve como si fueran las fuentes reales.

| Carpeta | Imita a |
|---|---|
| `statsbomb/` | StatsBomb Open Data (competiciones y partidos) |
| `openfootball/` | football.json de OpenFootball |
| `football-data/` | CSV de Football-Data.co.uk (liga principal y liga extra) |
| `clubelo/` | API de ClubElo |
| `api-football/` | API-Football v3 (status, ligas, partidos, jugadores paginados y un error de plan gratuito) |

La liga 128 de `api-football/leagues` lleva a propósito un país equivocado, para comprobar que `base_ligas.py resolver` la manda a revisión.
