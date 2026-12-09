---
name: once-ideal
description: >
  Onces ideales y plantillas fantasma dibujados en un campo. Esta skill debe usarse cuando el usuario pide «once ideal
  de la jornada», «once del mes de la liga», «once de jugadores en seguimiento», «plantilla fantasma», «shadow team»,
  «dibuja el 4-3-3 con estos jugadores» o «alternativas por puesto».
metadata:
  version: "0.3.0"
---

# Once ideal y plantilla fantasma

Aplica `reglas-scouting`. Lee la ficha del club para el sistema por defecto.

## Tipos
- **Once de jornada / mes** (fase de cantidad): mejores actuaciones observadas en una competición y periodo.
- **Once de seguimiento**: mejor candidato por puesto entre los SEGUIR, con alternativa.
- **Plantilla fantasma**: la plantilla de la próxima temporada con titular, alternativa y estado (sigue, renovar, necesidad, fichaje objetivo).

## Procedimiento
1. Fuente de jugadores: base de datos del departamento, hojas de partido, expedientes de `seguimiento-jugador` o datos normalizados. Nunca jugadores no observados o sin datos para el periodo.
2. Criterio explícito y escrito bajo el gráfico: valoración media en el periodo, mínimo de partidos vistos (≥ 2) o minutos, y desempate.
3. Construye `once.csv` (`puesto,jugador,equipo,nota,alternativa`). Puestos según sistema: 4-3-3, 4-4-2, 4-2-3-1, 3-5-2.
4. Dibuja: `python scripts/once_ideal.py once.csv --sistema 4-3-3 --titulo "Once ideal · Jornada 15" --subtitulo "Liga" --salida once` → SVG y PNG.
5. En Excel: hoja «Once del mes» de `excel-scouting`.

## Salida
Imagen del once + tabla de apoyo (puesto, jugador, equipo, partidos vistos, nota media, por qué entra) + 2–3 líneas de lectura (líneas fuertes, puestos sin candidato).
