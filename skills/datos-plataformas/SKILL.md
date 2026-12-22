---
name: datos-plataformas
description: >
  Trabajo con datos de plataformas de scouting: leer y normalizar exportaciones de Wyscout, Hudl/InStat, BeSoccer
  Pro, FBref, StatsBomb o Excel propios; calcular por 90 con muestra mínima; grupos de comparación; cuadrantes,
  rankings y radares. Esta skill debe usarse cuando el usuario pasa un Excel o CSV exportado, pide «analiza estos
  datos», «compara laterales», «cuadrantes de duelos aéreos», «ranking de goles por 90», «radar de X vs Y»,
  «búsqueda avanzada», «jugadores similares», o pregunta cómo exportar de una plataforma.
metadata:
  version: "0.7.0"
---

# Datos de plataformas

Aplica `reglas-scouting`. La plataforma da la tabla; el análisis se hace aquí, con trazabilidad.

## 1. Exportar (qué pedir al usuario)
Rutas en `references/plataformas.md`: Wyscout (Estadísticas o Advanced search → Exportar en Excel), FBref (Share & Export → Excel/CSV; desde 2026 solo datos básicos), BeSoccer Pro (búsqueda → columnas → guardar selección/exportar), InStat/Hudl (tablas y XML con licencia), Gesdep y LincePlus (exportaciones propias). Pide también competición, temporada y fecha de corte. Las fuentes gratuitas con descarga automática (football-data, StatsBomb, API-Football, ClubElo, OpenFootball) las gestiona `conectores-fuentes`; las exportaciones manuales (FBref) entran con `conectar.py importar fbref archivo.csv` para que queden en el manifiesto.

## 2. Normalizar
`python scripts/normalizar_exportacion.py archivo.xlsx --competicion "…" --temporada 2026-27 [--min-minutos 450]` → CSV con columnas canónicas, `*_p90` calculadas, `muestra_suficiente` y un JSON de calidad. Detecta la fuente; si no, `--mapeo mapeo.json` (`{"columna original": "canónica"}`). Resuelve cabeceras dobles de FBref y columnas duplicadas por 90 (`xG.1` = xG por 90). Aparta las filas «Promedio», «Promedio adversarios» y totales (exportación de equipo de Wyscout) en `*_resumen.csv`. Calcula `efectividad_tiro` (goles / remates) y `goles_menos_xg`, que en los informes se marcan con *.

Trampas conocidas por plataforma (detalle en `references/plataformas.md`):
- **Wyscout** no exporta en un archivo todos los equipos de una liga: equipo a equipo y unir con código. La búsqueda avanzada sí exporta todos los jugadores de una o varias ligas, con valor de mercado y vencimiento de contrato.
- **InStat** sí exporta la liga entera de equipos y separa porteros de jugadores de campo.
- **FBref**: «Get as Excel Workbook» descarga un archivo que hay que abrir y «Guardar como» libro de Excel antes de leerlo.
- Filtros de contexto que ya traen las plataformas (casa/fuera, marcador, franja de minutos, jugando con amarilla, posición específica): pregunta con cuál se exportó y anótalo en el corte.

Si los datos vienen de **varias fuentes**, primero `integracion-fuentes` (ID propio, unidades y coordenadas comunes).

## 3. Analizar
- **Grupo de comparación** declarado siempre: misma posición, liga y temporada, minutos mínimos, n.
- `python scripts/graficos_scouting.py cuadrantes datos.csv --x duelos_aereos --y duelos_aereos_ganados_pct --posicion DC --min-minutos 900 --destacar "Nombre" --fuente "…"` (líneas en media o mediana, 4 perfiles: volumen × eficacia).
- `… ranking --metrica goles_p90 --top 20` · `… radar --jugadores "A;B" --metricas "goles_p90,xg_p90,…"` (percentiles en el grupo).
- **Similares**: distancia entre perfiles de percentiles en 6–10 métricas del puesto; muestra el % de similitud y en qué se parecen y en qué no.
- **Búsqueda avanzada**: filtros de la ficha del club (edad, contrato, valor, minutos) + umbrales de métricas del perfil.
- **Dominancia y estilo antes de comparar:** un volumen por 90 alto puede ser del equipo, no del jugador (más posesión, más acciones). Compara dentro de equipos de estilo parecido o controla por posesión/acciones del equipo, y dilo en la lectura.
- **Dobles posiciones:** solo cuentan los minutos en cada puesto, con mínimo de 45 por partido, y distinguiendo sistema (carrilero de línea de tres ≠ lateral de línea de cuatro).
- **Definiciones del proveedor:** antes de cruzar dos fuentes, comprueba cómo define cada una la métrica (p. ej. duelo ganado) — ver `integracion-fuentes`.
- **Contexto de rival:** cuando sea posible, separa el rendimiento contra los primeros clasificados del resto.
- Reglas: no comparar entre ligas con percentiles; xG de un solo modelo por comparación; nada de por 90 con < 450 min.
- **Analizar «toda la liga» no tiene sentido**: filtra siempre por posición específica, minutos y edad antes de graficar.
- **Dispersión**: elige dos variables relacionadas (remates × goles, duelos aéreos/90 × % ganados, pases largos intentados × completados) y dibuja las líneas de media. Con el mismo porcentaje, vale más quien sostiene más volumen.
- **Métricas propias de plataforma** (ELO, REAP, potencial y valor de BeSoccer Pro; índice InStat): se citan con su nombre y proveedor, no se mezclan con la valoración del scout. Umbrales REAP: > 1,5 destaca; 1–1,5 a tener en cuenta; < 1 no destaca.
- **Porteros** (para rival o fichaje): PSxG recibido, % de pases largos (> 40 yardas), centros recibidos frente a centros detenidos.

- Definiciones y requisitos de xG, PSxG, xT, xBU, Packing, PPDA, field tilt y otras: `references/metricas_avanzadas.md`.

## 4. Salida
Tabla, gráficos PNG con grupo y fuente al pie, y 3 lecturas con su límite. Para cuadros de mando, `powerbi-scouting`; para hojas de trabajo, `excel-scouting`.
