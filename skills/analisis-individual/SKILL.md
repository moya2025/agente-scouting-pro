---
name: analisis-individual
description: >
  Evaluación técnica, táctica, física y psicológica de un jugador con la metodología del agente: perfil del puesto,
  cuatro bloques, tres factores, contexto y veredicto. Esta skill debe usarse cuando el usuario pide «evalúa a X»,
  «qué tal es X como lateral», «valora a X para nuestro modelo», «fortalezas y debilidades de X», «nota de X», o
  cuando `informe-scouting-jugador` o `scouting-completo` necesitan el juicio antes de redactar.
metadata:
  version: "0.8.0"
---

# Análisis individual

Aplica `reglas-scouting` y la ficha del club. Esta skill produce el **juicio**; `informe-scouting-jugador` lo maqueta.

## 1. Entradas
Dossier (`investigacion-jugador`), datos con grupo de comparación (`datos-plataformas`), vídeo codificado (`videoanalisis-scouting`), observaciones propias, perfil de la persona (`perfil-persona`) y contexto (`contexto-observacion`).

## 2. Evaluación
- **Puesto y subperfil**: el que juega (observado), el que dice la plataforma y el que necesita el club. No los confundas.
- **Cuatro bloques** con evidencia por ítem (metodología en `../reglas-scouting/references/metodologia.md`): técnico-táctico defensivo, técnico-táctico ofensivo, físico, psicológico. Nota 1–10 solo con evidencia; si no, «sin evidencia suficiente».
- **Tres factores**: adaptación, condiciones económicas, rentabilidad futura.
- **Encaje con la ficha**: tabla rasgo · tipo (imprescindible/deseable/descartante) · estado (cumple/no cumple/sin evidencia) · evidencia (partido, minuto o dato).
- **Contexto**: en qué condiciones rinde y en cuáles no (rival, marcador, bloque del equipo).
- **Deficiencias**: cada una con el formato del catálogo de `conocimiento-juego` (síntoma, dato o clip, causas posibles, corrección). Las técnicas, solo con vídeo; los criterios de ejecución están en `conocimiento-juego/references/tecnica.md`.
- **Datos de la base local** (si hay): `base_ligas.py consultar jugadores --liga X` y la tabla `jugadores_partido` dan minutos, posición y producción partido a partido.
- **Margen de mejora** y edad/maduración (`talento-cantera` si es joven).

## 3. Veredicto
A Fichar / B Seguimiento / C Observar + potencial 1–5 + 3 palabras que lo definen + por qué lo valoro. Señales divididas → `consejo-veredicto`. Escribe «qué cambiaría el veredicto» en condiciones medibles.

## 4. Salida
`analisis.md` con las tablas anteriores, listo para `informe-scouting-jugador` (E2, E3 o E1) y para el expediente de `seguimiento-jugador`.
