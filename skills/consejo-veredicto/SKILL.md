---
name: consejo-veredicto
description: >
  Consejo de tres voces (patrón «council» de ECC) para decisiones de scouting con señales divididas: A Fichar,
  B Seguimiento o C Observar dudoso, elegir entre dos candidatos, fichar ya o esperar, cesión o traspaso. Esta skill
  debe usarse cuando el usuario pregunta «¿lo fichamos?», «¿A o B?», «¿cuál de los dos?», «dame segundas opiniones»,
  o cuando el orquestador detecta que datos, vídeo y contexto apuntan a veredictos distintos.
metadata:
  version: "0.1.0"
---

# Consejo de veredicto

Aplica `reglas-scouting`. Es para decidir con ambigüedad, no para revisar cifras (eso es `evaluar-informe`) ni para preguntas con respuesta clara.

## 1. Pregunta única
Reduce la decisión a una frase: qué se decide, con qué restricciones (ficha del club, presupuesto, plazo) y qué significa acertar. Si no se puede formular, haz una pregunta al usuario antes de convocar.

## 2. Posición del director (tú) primero
Antes de leer a nadie, escribe: posición inicial, tres razones y el riesgo principal. Evita que la síntesis copie a las voces.

## 3. Tres voces independientes
Lanza tres subagentes en paralelo con **solo** la pregunta y un resumen compacto de evidencias (dossier, datos, conteos de vídeo, ficha del club), sin la conversación. Sin herramienta de subagentes, escribe cada voz por separado sin mirar las anteriores.

| Voz | Mirada | Pregunta guía |
|---|---|---|
| **Escéptico** | Rompe premisas | ¿Qué estamos dando por cierto que no está probado? ¿La muestra es suficiente? ¿El contexto (rival, liga, minutos) infla o hunde los números? |
| **Pragmático** | Mercado y club | ¿Es viable (coste, salario, operación, normativa, plazo)? ¿Qué pasa si no lo fichamos y qué alternativa hay en la lista? |
| **Crítico** | Riesgo | ¿Cómo puede salir mal? Lesiones públicas, disciplina, adaptación, dependencia de un sistema concreto, caída de rendimiento al subir de nivel. |

Cada voz devuelve: veredicto propuesto (A/B/C), 3 razones con evidencia, la condición que le haría cambiar de opinión.

## 4. Síntesis
- Tabla: voz · veredicto · razón principal · condición de cambio.
- Decisión final con una frase de por qué gana, y el disenso que queda abierto.
- Convierte las condiciones de cambio en los «filtros de decisión» medibles del informe (G1–G4) y en «qué cambiaría el dictamen».
- Si las tres voces y tú coincidís, dilo y no infles el apartado.
