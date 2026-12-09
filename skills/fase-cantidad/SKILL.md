---
name: fase-cantidad
description: >
  Fase de cantidad o exploración del scouting: ver mucho y filtrar rápido. Esta skill debe usarse cuando el usuario
  pide «planifica los partidos de la semana», «reparte partidos entre scouts», «hoja de partido», «control de
  visionados», «primer filtro de laterales», «listado de 10 por puesto», «fin de contrato en ligas B», o pasa
  exportaciones o notas de muchos jugadores para hacer una criba inicial.
metadata:
  version: "0.3.0"
---

# Fase de cantidad (exploración)

Aplica `reglas-scouting` y lee la ficha del club (`ficha-club`). Objetivo: muchos jugadores vistos con un criterio común y un primer filtro trazable. Resultado: 10 candidatos por puesto y scout.

## 1. Planificar
- Prioriza puestos de necesidad (bloque 6 de la ficha) y ligas A, después B y C.
- Búsquedas típicas: fin de contrato (≤ 18 meses), pocos minutos en su club, cedidos, filiales, jugadores con contexto especial.
- Reparte partidos sin solapes: hoja **Control de partidos** (`excel-scouting`): scout, fecha, semana, competición, local, visitante, directo o vídeo.
- Prepara cada partido: alineaciones, situación contractual, rol y nivel de ambos equipos. Céntrate en uno de los dos equipos.

## 2. Observar y registrar
- **Hoja de partido** por partido, mínimo 4 jugadores: dorsal, nombre, año, pie, posición habitual y otras, valoración 1–10 por bloque (técnico, táctico, físico, psicológico), veredicto A Fichar / B Seguimiento / C Observar, potencial 1–5, comentario de 1–2 líneas con lo observable.
- Anota contexto (local/visitante, marcador, nivel del rival) con `contexto-observacion`.
- Con vídeo: codificación rápida con el codificador (`videoanalisis-scouting`), sin buscar exhaustividad.

## 3. Filtrar con datos
- Si hay exportaciones (Wyscout, BeSoccer Pro, FBref), normalízalas con `datos-plataformas` y aplica filtros de la ficha (edad, minutos, contrato, valor) y 2–3 métricas del perfil del puesto.
- El dato abre o cierra la puerta a ver vídeo; no sustituye la observación.

## 4. Salida
- **Base de datos** actualizada (posición, perfil, año, nombre, equipo, liga, comentarios, valoración, conclusión SEGUIR/DESCARTAR/FICHAR).
- Listado por puesto (máximo 10) con motivo de entrada y siguiente paso. Pasa a `fase-calidad` los SEGUIR.
- Once ideal del mes de las ligas A con `once-ideal`.
