---
name: investigacion-jugador
description: >
  Investigación de un jugador con fuentes públicas y plataformas del usuario: ficha contrastada, estadísticas por
  corte, partidos de referencia y huecos. Esta skill debe usarse cuando el usuario pide «investiga a X», «búscame todo
  de X», «quién es X», «datos de X esta temporada», o como primer paso de un informe o un seguimiento. En entornos con
  subagentes la ejecuta el agente `investigador-jugador`.
metadata:
  version: "0.3.0"
---

# Investigación del jugador

Aplica `reglas-scouting`. Produce hechos verificables, no opiniones.

## Mapa de fuentes (por orden de fiabilidad)
1. Oficiales: web del club, liga y federación (actas, fichas, partes).
2. Plataformas con licencia del usuario: exportaciones de Wyscout, Hudl, BeSoccer Pro (búsqueda, trayectoria, lesiones, similares). Pide la exportación; no se accede por él.
3. Públicas de datos: FBref (solo básicas desde 2026), Transfermarkt (contrato y valor con fecha), Understat (xG en 5 grandes ligas), FotMob (consulta).
4. Prensa local del club y del país de origen, entrevistas.

## Procedimiento (recuperación iterativa, máximo 3 ciclos)
1. Ficha: nacimiento, altura, pie, posiciones, club, contrato, selección. Dos fuentes por dato; discrepancias a la vista.
2. Estadísticas por temporada y competición, cada una con fuente y corte. No mezclar cortes de fuentes distintas.
3. Partidos de referencia (3–5) con **Consta** y **Lectura**.
4. Contexto de su equipo (`contexto-observacion`).
5. Huecos y fuentes bloqueadas. Si una web bloquea la lectura, no se rodea.

## Salida
`dossier.md` (tablas de ficha, estadísticas, partidos, contexto, discrepancias, huecos, URL) y línea final `status · resumen · siguientes pasos`. Se adjunta al expediente de `seguimiento-jugador`.
