---
name: fase-calidad
description: >
  Fase de calidad o contraste del scouting: confirmar con fiabilidad lo visto en la fase de cantidad. Esta skill debe
  usarse cuando el usuario pide «contrasta a este jugador», «cruce de scouts», «es fiable la valoración», «cuántas
  veces lo hemos visto», «informe de calidad», «lista corta de 15–20 por puesto», o quiere comparar observaciones de
  varios scouts o partidos de un mismo jugador.
metadata:
  version: "0.7.0"
---

# Fase de calidad (contraste)

Aplica `reglas-scouting` y la ficha del club. Objetivo: que la valoración no dependa de un partido ni de un observador.

## 1. Cobertura mínima por candidato
- 6–7 visionados en contextos distintos (local/visitante, rival fuerte/débil, ganando/perdiendo, competición, momento de temporada) y, si es posible, uno en directo.
- Tabla de cobertura: partido · fecha · contexto · observador · tipo (directo/vídeo) · valoración. Señala los contextos que faltan (lista en `contexto-observacion`).
- **Un informe por partido visto**, nunca uno que resuma varios: así se pueden cruzar después (lo hacen Gesdep, Wyscout y BeSoccer Pro).
- Si hay plataforma con vídeo: playlist del jugador con las acciones del perfil (incluir o descartar una a una), dibujos sobre las acciones clave y la playlist adjunta al informe.

- **Varios observadores mejor que uno:** pide al menos dos scouts distintos por candidato de la lista corta antes de recomendar; muchos informes de varias personas valen más que muchos de una sola.
- **Calendario de temporada** (si el club lo usa): exploración amplia hasta mitad de temporada → filtro con criterios de la ficha → lista corta por puesto en primavera, estudiada por encaje con los jugadores propios del puesto y con el entrenador.

## 2. Fiabilidad
- **Intraobservador**: el mismo scout, varios partidos → ¿la valoración es estable? Desviación ≥ 2 puntos = revisar.
- **Interobservador**: varios scouts, mismo jugador → comparar valoraciones por bloque. Con vídeo codificado por dos personas, mide la concordancia con `observacion-sistematica` (kappa).
- Sesgos a vigilar: efecto halo de un gran partido, nombre o club grande, edad relativa y maduración en jóvenes (`talento-cantera`).

- **Profecía autocumplida:** si el scout llegó sabiendo que «el 12 es bueno», marca esa observación; el dato mide a todos igual y sirve de contraste.

## 3. Profundizar
- **Compara siempre con el jugador propio del puesto** (y con el canterano que viene detrás): si el que se va tiene un registro único que el candidato no tiene, es una alerta explícita.
- Perfil completo de la persona con `perfil-persona` (carácter, entorno, adaptación, lesiones públicas).
- Datos de dos temporadas con grupo de comparación (`datos-plataformas`).
- Encaje con la ficha: imprescindibles y descartantes con estado cumple / no cumple / sin evidencia.

## 4. Salida
- **Informe de calidad** por candidato (estructura E3 de `informe-scouting-jugador`) con la tabla de cobertura y la fiabilidad.
- Lista corta de 15–20 por puesto, ordenada, con lo que falta para decidir. Pasa a decisión (`departamento-scouting` ranking E6, `consejo-veredicto`).
- Abre o actualiza el expediente con `seguimiento-jugador`.
