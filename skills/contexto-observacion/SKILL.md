---
name: contexto-observacion
description: >
  Contexto de cada observación y de cada dato: variables situacionales del partido, nivel de equipo y liga, rol del
  jugador y momento de temporada. Esta skill debe usarse cuando el usuario pide «pon en contexto», «contra quién lo
  hizo», «cómo rinde fuera de casa», «es por el equipo o por él», «nivel de la liga», o siempre que otra skill compare
  rendimientos entre partidos, equipos o ligas.
metadata:
  version: "0.4.0"
---

# Contexto de la observación

Aplica `reglas-scouting`. Un rendimiento sin contexto no se puede comparar.

## Variables de partido (anotar siempre)
Local/visitante · marcador en cada fase · nivel del rival (posición, ELO de equipo si hay BeSoccer Pro) · estilo dominante (iniciativa o espera) · modelo del rival · competición · minutos jugados y puesto real · estado del campo y clima si influye.

## Variables de equipo y liga
- Rol del jugador en su equipo (titular, rotación, revulsivo) y modelo de su equipo (bloque, posesión).
- Nivel de la liga y del grupo: por cuánto hay que ajustar lo que hace (un dato en Segunda RFEF no se compara directamente con Segunda División).
- Momento de temporada: pretemporada, racha, cambio de entrenador, lesiones del equipo.

## Uso
- **Regla del scout: ver al jugador un mínimo de veces y en contextos distintos.** Lista de contextos a cubrir: local / visitante · rival superior / igualado / inferior · ganando / empatando / perdiendo · titular / suplente · partido completo / sustituido · con amonestación · franja de minutos (inicio, final de partido) · competición (liga, copa, europea).
- Partidos filtrados por contexto (como hace BeSoccer Pro: perdidos, fuera de casa, rival igualado) para ver si el jugador mantiene el nivel. En Wyscout los mismos filtros (casa/fuera, marcador, franja, amonestado) existen para exportar estadísticas: anota cuál se usó.
- **Contexto de trayectoria**: equipos y entrenadores por los que pasó (estilo en el que se formó), ligas equivalentes y rendimiento relativo a su población (REAP si hay BeSoccer Pro).
- En datos: comparar solo dentro del mismo grupo (misma liga, temporada y posición); entre ligas, describir sin percentiles.
- En vídeo: el codificador guarda el campo `contexto`; resúmelo por contexto (p. ej. «6 de 8 acciones negativas, perdiendo»).

## Salida
Tabla de contexto por partido observado + 2–3 conclusiones del tipo «rinde peor ante bloques altos» con evidencia. Se usa en `analisis-individual`, `fase-calidad` y `analisis-rival`.
