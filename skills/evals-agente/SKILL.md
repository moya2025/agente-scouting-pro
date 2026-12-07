---
name: evals-agente
description: >
  Mide la calidad del propio agente de scouting (patrón eval-harness de ECC): casos de capacidad con pass@k, pruebas
  de regresión con pass^k, graders de código, modelo y humano, y registro de resultados. Esta skill debe usarse cuando
  el usuario pide «evalúa el agente», «pasa los tests», «comprueba que no se ha roto nada», «compara la versión
  nueva con la anterior», «cómo de bien funciona el agente», antes de cambiar una skill o una regla, o al preparar una formación
  sobre cómo medir agentes.
metadata:
  version: "0.1.0"
---

# Evals del agente

Aplica `reglas-scouting`. Evaluar un informe (`evaluar-informe`) no es lo mismo que evaluar el agente: aquí se mide si el agente, ante los mismos casos, sigue haciendo bien su trabajo cuando cambian las skills, las reglas o el modelo.

## 1. Regresión (rápida, automática)
```
python scripts/regresion.py [--k 3] [--sin-video] [--sin-navegador] [--pdf-referencia INFORME.pdf --estructura E1]
```
R1–R5 en `references/casos.md`. Debe pasar entero (pass^k) antes de dar por buena una modificación. Si algo falla, no se publica el cambio: se arregla o se revierte.

## 2. Capacidad (con criterio)
1. Elige casos de `references/casos.md` (C1–C10) según lo que cambió. Para un cambio en redacción: C1, C2, C6. En vídeo: C4. En la ficha: C7, C8.
2. Ejecuta cada caso k veces (k = 3 por defecto) en conversaciones o subagentes nuevos, sin contexto previo.
3. Califica con el grader indicado: validador (código), `evaluador-informes` con la rúbrica (modelo) o pide revisión al usuario (humano: muestra qué revisar y por qué).
4. pass@k = al menos un intento APTO. Objetivo ≥ 0,9 sobre el conjunto.

## 3. Definir casos nuevos (antes de cambiar el agente)
Cuando el usuario quiera una capacidad nueva («que haga informes trimestrales», «que lea exportaciones de Wyscout»), escribe primero el caso en `casos.md` con: petición, entradas, criterios verificables y grader. Después se cambia la skill y se mide.

## 4. Informe de evals
```
EVALS · <fecha> · versión <plugin>
Regresión: R1 PASS^3 · R2 PASS^3 · R3 PASS^3 · R4 OMITIDA (sin Playwright) · R5 PASS^3
Capacidad: C1 3/3 · C2 2/3 · C6 3/3 → pass@3 = 1,0
Media rúbrica: 4,3 (antes 4,1) · Iteraciones medias hasta APTO: 1,7
Cambios recomendados: <1–3, con el caso que los motiva>
```
Añádelo a `evals/registro.md`. Evita ajustar las skills a los ejemplos concretos de los casos (sobreajuste): si un cambio solo mejora un caso, desconfía.
