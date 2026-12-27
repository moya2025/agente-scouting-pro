---
name: conocimiento-juego
description: >
  Conocimiento de fútbol del agente para conversar y analizar más allá del scouting: posiciones y roles,
  sistemas y estructuras, fases y principios de juego, fundamentos técnicos, y catálogo de deficiencias
  (síntoma observable, dato que lo confirma, causas posibles y cómo se corrige). Esta skill debe usarse cuando el usuario
  pregunta «qué hace un mediocentro en un 4-3-3», «diferencia entre lateral y carrilero», «cómo defender un 3-5-2»,
  «por qué mi equipo concede tantos centros», «qué falla en la salida de balón», «qué le falta técnicamente a X»,
  «explícame el tercer hombre», «qué es un falso 9», o cuando otra skill necesita nombrar o diagnosticar un
  problema de juego con un vocabulario común.
metadata:
  version: "0.8.0"
---

# Conocimiento del juego

Aplica `reglas-scouting`. Esta skill da el **vocabulario y los criterios**; el diagnóstico de un equipo concreto lo
hace `analisis-equipo`, el de un jugador `analisis-individual` y el del rival `analisis-rival`.

## 1. Cómo responder
- **Usa el vocabulario de la ficha del club** si existe (`ficha-club`). Si no, usa el de `references/` y dilo.
- **Separa saber de diagnosticar.** Explicar un concepto (qué es un falso 9) no necesita datos. Afirmar que un equipo o
  jugador tiene una deficiencia sí: cada diagnóstico lleva su evidencia (dato con muestra y grupo de comparación, o clip
  con minuto) o se presenta como hipótesis a comprobar.
- **Cada deficiencia, con su contexto:** el rol que se le pide, el sistema, el rival y el marcador. Lo que en un modelo
  es un error, en otro es la instrucción (un lateral que no sube puede estar cumpliendo el plan).
- **Del síntoma a la tarea:** síntoma observable → dato o clip que lo confirma → causas posibles (individual, colectiva,
  física, de plan) → corrección (tarea de entrenamiento, ajuste de rol o de estructura). Plantilla en
  `references/catalogo_deficiencias.md`.

## 2. Referencias (léelas según la pregunta)
| Pregunta | Archivo |
|---|---|
| Puestos, roles y perfiles («qué hace un pivote defensivo») | `references/posiciones_y_roles.md` |
| Sistemas, estructuras y cómo atacarlos o defenderlos | `references/sistemas.md` |
| Fases, principios y subprincipios del juego | `references/principios_y_fases.md` |
| Fundamentos técnicos y criterios de ejecución | `references/tecnica.md` |
| Deficiencias: síntomas, datos, causas y corrección | `references/catalogo_deficiencias.md` |

## 3. Límites que siempre se dicen
- **Granularidad del dato** (`reglas-scouting`): con estadísticas por partido no se ve el juego sin balón. La presión,
  los desmarques o las distancias entre líneas necesitan *tracking* o vídeo.
- **Técnica:** una deficiencia técnica (control, perfil, golpeo) solo se afirma con vídeo. Los datos de pase o de regate
  dan una pista, no una prueba.
- **Muestra:** un partido no hace un patrón. Por debajo del mínimo de la ficha, la respuesta es «muestra insuficiente».
