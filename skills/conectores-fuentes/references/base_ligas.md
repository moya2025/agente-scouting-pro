# Base de datos de ligas (datos/ligas.sqlite)

SQLite: un solo archivo, sin servidor, se abre con DB Browser for SQLite, DBeaver, Python, Power BI (conector ODBC) o se exporta a CSV.

## Tablas

| Tabla | Clave | Columnas |
|---|---|---|
| `ligas` | `id` (ES1, ENG2, ARG1…) | nombre, pais, nivel (0 = competición internacional), genero, calendario (`europeo` 2024-25 / `anual` 2024), interes (1 alto – 3 bajo) |
| `codigos` | (`liga_id`, `fuente`) | codigo, estado (`propuesto`, `verificado`, `revision`), nota |
| `partidos` | única por fuente, liga, temporada, fecha y equipos | local, visitante, clave_local, clave_visitante, goles, id_fuente, extra (JSON con tiros, córners, tarjetas… o la jornada) |
| `equipos` | (`fuente`, `nombre_fuente`) | clave (para unir fuentes), pais |
| `elo` | (`fecha`, `club`) | clave, pais, nivel, elo, liga_id (por país y nivel) |

## Flujo de datos

```mermaid
flowchart LR
  S[ligas_interes.csv<br/>semilla o del club] -->|sembrar| L[(ligas + codigos)]
  C[datos/crudo/*<br/>caché de descargas] -->|resolver| L
  C -->|cargar| P[(partidos · equipos · elo)]
  L --> P
  P -->|consultar / sql| R[Informes · datos-plataformas]
  P -->|exportar| X[CSV para Power BI / Excel]
```

## Claves de equipo

`clave_equipo()` quita tildes, mayúsculas y siglas de forma jurídica (FC, CF, CD, UD, Real, Club…). Así «Club Atlético de Madrid» y «Atlético Madrid» quedan como `atletico madrid`. Cuando dos equipos distintos coinciden o uno no se une, el club lo arregla en `club/equipos_alias.csv` (columnas `alias,canonico`). Para jugadores se usa el cruce completo de `integracion-fuentes`.

## Consultas útiles

```sql
-- Rendimiento como local frente a visitante por equipo (football-data)
SELECT clave_local AS equipo, round(avg(goles_local),2) AS gf_casa, round(avg(goles_visitante),2) AS gc_casa
FROM partidos WHERE liga_id='ES1' AND temporada='2024-25' AND fuente='football-data' GROUP BY 1 ORDER BY 2 DESC;

-- Qué partidos tienen eventos de StatsBomb descargados
SELECT fecha, local, visitante FROM partidos WHERE fuente='statsbomb' AND json_extract(extra,'$.eventos')=1;

-- Fuerza media de cada liga según ClubElo en una fecha
SELECT liga_id, round(avg(elo)) AS elo_medio, count(*) AS clubes FROM elo WHERE fecha='2025-01-15' GROUP BY 1 ORDER BY 2 DESC;

-- Tiros y tiros a puerta del local (football-data, en extra)
SELECT local, sum(json_extract(extra,'$.HS')) AS tiros, sum(json_extract(extra,'$.HST')) AS a_puerta FROM partidos
WHERE fuente='football-data' AND liga_id='ES1' GROUP BY 1;
```
