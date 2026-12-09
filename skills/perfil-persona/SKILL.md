---
name: perfil-persona
description: >
  Perfil completo de la persona (no solo del futbolista): trayectoria, entorno deportivo, carácter observable,
  adaptación, idiomas, lesiones públicas, representante, formación y maduración. Esta skill debe usarse cuando el
  usuario pide «conoce a la persona», «análisis completo de X», «cómo es X fuera del campo», «se adaptaría a nuestro
  club», «personalidad y entorno de X», o en la fase de calidad antes de decidir.
metadata:
  version: "0.3.0"
---

# Perfil de la persona

Aplica `reglas-scouting` con especial cuidado: son datos de una persona. Solo información pública, profesional y relevante para el rendimiento y la adaptación.

## Qué se recoge
| Bloque | Contenido | Fuentes |
|---|---|---|
| Trayectoria | Clubes, entrenadores, cesiones, tipo de fichajes, minutos por etapa, saltos de categoría | Web de clubes y ligas, BeSoccer Pro (trayectoria), prensa |
| Formación | Cantera, edad de llegada, selecciones inferiores | Federaciones, prensa local |
| Carácter observable | Liderazgo, comunicación en campo, reacción al error, disciplina (tarjetas por protesta), capitanías | Vídeo, actas, declaraciones públicas |
| Entorno deportivo | Representante/agencia, relación pública con su club, situación contractual | Ficha de plataforma, prensa |
| Adaptación | Idiomas, experiencia en otros países, apoyo que necesitaría (plan, no filtro) | Entrevistas, trayectoria |
| Salud deportiva | Lesiones **públicas** y días de baja, sin especular diagnósticos | Partes oficiales, BeSoccer Pro (lesiones) |
| Maduración | Edad, mes de nacimiento (efecto edad relativa), madurez física aparente | `talento-cantera` |

## Reglas
- Nunca religión, origen étnico, orientación, salud no pública ni vida privada. Menores: nada de entorno familiar ni datos de contacto.
- Cada dato con fuente y fecha; los rumores se marcan como tales o no se usan.
- Lo que solo se puede saber hablando con su entorno se anota como **pregunta para el contacto** (entrenadores de formación, compañeros), no se inventa.

## Salida
Bloque «Persona» para el informe (½–1 página) + lista de preguntas para contactos + riesgos y apoyos de adaptación. Se archiva en el expediente de `seguimiento-jugador`.
