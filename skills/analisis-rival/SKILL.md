---
name: analisis-rival
description: >
  Análisis del rival para preparar un partido: modelo de juego, fases, ABP, goles a favor y en contra, jugadores
  influyentes y plan. Esta skill debe usarse cuando el usuario pide «informe del rival», «cómo juega el próximo
  rival», «análisis del Real X», «goles del rival por carril», «ABP del rival», «videoinforme del rival», o pasa
  vídeo, datos o informes de partido (p. ej. PDF de Wyscout) de un equipo contrario.
metadata:
  version: "0.3.0"
---

# Análisis del rival

Aplica `reglas-scouting`. El destinatario es el cuerpo técnico: concreto, accionable, con imágenes.

## 1. Material
- Últimos 3–5 partidos del rival (vídeo propio o de plataforma), alineaciones por jornada, informes de partido de la plataforma (formaciones con % de tiempo, recuperaciones y pérdidas por zonas, tiros con xG, PPDA) y estadísticas exportadas.
- Contexto: clasificación, racha, bajas, entrenador y cambios recientes (`contexto-observacion`).

## 2. Codificar
- Con el codificador (`videoanalisis-scouting`), instrumento de rival: inicio (corto/largo), creación, finalización, pérdida→transición defensiva, recuperación→transición ofensiva, bloque defensivo (alto/medio/bajo), presión tras pérdida, ABP a favor y en contra (lanzador, zona, rematador).
- Goles a favor y en contra en la hoja **Registro de goles** (`excel-scouting`): carril (izquierdo, central, derecho) × tipo (combinatorio, directo, contraataque, estrategia). La hoja «Goles rival» calcula la matriz.

## 3. Analizar
- Modelo por fases y comportamientos por bloque; estructura ofensiva y defensiva con imágenes anotadas.
- Patrones: por dónde ataca y por dónde le hacen daño (matriz de goles), intensidad de presión (PPDA si hay dato), zonas de recuperación y pérdida.
- Jugadores influyentes y decisivos: rol, perfil, pie, fortalezas y cómo neutralizarlos.
- ABP: ofensiva (lanzadores, movimientos, rematadores) y defensiva (zonal/individual/mixta, rechaces).

## 4. Salida
- Informe estructura **E4** (`informe-scouting-jugador/references/PROMPT_HTML_INFORMES.md`) o resumen de 2 páginas.
- Videoinforme rival por fases con `EXPORTAR_CLIPS` (agrupar por fase).
- Cierre: 3–5 claves para el plan de partido (qué explotar, qué neutralizar) y 3 preguntas para el entrenador.
- Pasa por `evaluar-informe` (estructura E4).
