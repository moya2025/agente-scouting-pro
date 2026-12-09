---
name: datos-plataformas
description: >
  Trabajo con datos de plataformas de scouting: leer y normalizar exportaciones de Wyscout, Hudl/InStat, BeSoccer
  Pro, FBref, StatsBomb o Excel propios; calcular por 90 con muestra mínima; grupos de comparación; cuadrantes,
  rankings y radares. Esta skill debe usarse cuando el usuario pasa un Excel o CSV exportado, pide «analiza estos
  datos», «compara laterales», «cuadrantes de duelos aéreos», «ranking de goles por 90», «radar de X vs Y»,
  «búsqueda avanzada», «jugadores similares», o pregunta cómo exportar de una plataforma.
metadata:
  version: "0.3.0"
---

# Datos de plataformas

Aplica `reglas-scouting`. La plataforma da la tabla; el análisis se hace aquí, con trazabilidad.

## 1. Exportar (qué pedir al usuario)
Rutas en `references/plataformas.md`: Wyscout (Estadísticas o Advanced search → Exportar en Excel), FBref (Share & Export → Excel/CSV; desde 2026 solo datos básicos), BeSoccer Pro (búsqueda → columnas → guardar selección/exportar), InStat/Hudl (tablas y XML con licencia), Gesdep y LincePlus (exportaciones propias). Pide también competición, temporada y fecha de corte.

## 2. Normalizar
`python scripts/normalizar_exportacion.py archivo.xlsx --competicion "…" --temporada 2026-27 [--min-minutos 450]` → CSV con columnas canónicas, `*_p90` calculadas, `muestra_suficiente` y un JSON de calidad. Detecta la fuente; si no, `--mapeo mapeo.json` (`{"columna original": "canónica"}`). Resuelve cabeceras dobles de FBref y columnas duplicadas por 90.

## 3. Analizar
- **Grupo de comparación** declarado siempre: misma posición, liga y temporada, minutos mínimos, n.
- `python scripts/graficos_scouting.py cuadrantes datos.csv --x duelos_aereos --y duelos_aereos_ganados_pct --posicion DC --min-minutos 900 --destacar "Nombre" --fuente "…"` (líneas en media o mediana, 4 perfiles: volumen × eficacia).
- `… ranking --metrica goles_p90 --top 20` · `… radar --jugadores "A;B" --metricas "goles_p90,xg_p90,…"` (percentiles en el grupo).
- **Similares**: distancia entre perfiles de percentiles en 6–10 métricas del puesto; muestra el % de similitud y en qué se parecen y en qué no.
- **Búsqueda avanzada**: filtros de la ficha del club (edad, contrato, valor, minutos) + umbrales de métricas del perfil.
- Reglas: no comparar entre ligas con percentiles; xG de un solo modelo por comparación; nada de por 90 con < 450 min.

## 4. Salida
Tabla, gráficos PNG con grupo y fuente al pie, y 3 lecturas con su límite. Para cuadros de mando, `powerbi-scouting`; para hojas de trabajo, `excel-scouting`.
