---
name: excel-scouting
description: >
  Libro de Excel del departamento de scouting: base de datos de jugadores, control de partidos visionados, once del
  mes, registro y matriz de goles (carril × tipo), seguimiento. Esta skill debe usarse cuando el usuario pide «monta el
  Excel de scouting», «plantilla de base de datos», «control de partidos», «informe de goles del rival en Excel»,
  «pásalo a Excel», o trabaja sin plataformas de pago.
metadata:
  version: "0.3.0"
---

# Excel de scouting

Aplica `reglas-scouting`. Si el usuario pide expresamente un archivo .xlsx, sigue también la skill de Excel del entorno para el formato.

## Generar el libro
`python scripts/excel_scouting.py --salida SCOUTING_2026-27.xlsx --temporada 2026-27 --categoria Senior [--jugadores normalizado.csv] [--posiciones "POR,LD,…"]`

| Hoja | Para qué | Detalles |
|---|---|---|
| Base de datos | Todos los jugadores observados | Posición, perfil, año, nombre, equipo, liga, pie, contrato, comentarios, valoración 1–10, potencial, veredicto A/B/C, conclusión SEGUIR/DESCARTAR/FICHAR, scout, última observación; listas desplegables, autofiltro, colores por nota |
| Control de partidos | Quién ve qué y cuándo | Scout, fecha, semana ISO automática, liga, local, visitante, directo/vídeo, informe hecho |
| Once del mes | Once dibujado en celdas | 4-3-3 editable; para imagen usa `once-ideal` |
| Registro de goles | Un gol por fila | A favor/en contra, carril, tipo, subtipo, rematador, asistente |
| Goles rival | Matriz carril × tipo | Fórmulas `COUNTIFS` a favor y en contra + conclusiones |
| Seguimiento | Entradas fechadas por jugador | Tendencia, alerta y próximo paso (`seguimiento-jugador`) |

## Uso con el agente
- Si el usuario devuelve el libro relleno, léelo con pandas y úsalo como fuente de `fase-cantidad`, `once-ideal`, `analisis-rival` y `seguimiento-jugador`.
- Para listados: filtra por posición, perfil, año y conclusión, ordena por valoración y explica el filtro aplicado.
