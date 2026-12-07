---
name: evaluar-informe
description: >
  Control de calidad de cualquier informe de scouting antes de entregarlo (patrón generador–evaluador y eval-harness
  de ECC): validador automático + rúbrica estricta de 8 criterios + bucle de corrección. Esta skill debe usarse siempre
  al terminar un informe, ranking, informe de rival o videoinforme, y cuando el usuario pide «revisa este informe»,
  «evalúa el informe», «qué nota le pones», «está listo para publicar» o pasa un PDF/HTML de scouting para revisar.
metadata:
  version: "0.1.0"
---

# Evaluar un informe

Aplica `reglas-scouting`. La idea, tomada del harness generador–evaluador: quien escribe un informe tiende a darlo por bueno. La evaluación la hace un evaluador separado, estricto y sin acceso al razonamiento del redactor.

## 1. Validador automático (grader de código)
```
python scripts/validar_informe.py INFORME.pdf --estructura E1 [--csv eventos.csv]
```
- Revisa palabras prohibidas, proveedores ocultos y enlaces internos, observación presencial, percentiles y radares sin población, fuentes, veredicto, Consta/Lectura, páginas, restos de plantilla y que los conteos de vídeo no superen al CSV validado.
- Salida con `status`, `summary`, `checks`, `next_actions`. Con `--json` para encadenar.
- Errores → se corrigen antes de pasar a la rúbrica. Avisos → se resuelven (preguntar al usuario si vio el partido, añadir escala al radar…).

## 2. Rúbrica (grader de modelo)
- Lanza el agente `evaluador-informes` con: el archivo, el encargo, la ficha del club (si hay) y `references/rubrica.md`. **No** le pases la conversación ni los borradores: así no se ancla al relato del redactor.
- Sin herramienta de subagentes: evalúa tú mismo siguiendo la rúbrica al pie de la letra, sobre las imágenes de las páginas (`pdftoppm -r 60 -png`) y el texto, después de haber cerrado la redacción.
- Umbral de APTO en la rúbrica (críticos C1, C2 y C6 ≥ 4; ninguno < 3; media ≥ 4,0).

## 3. Bucle
1. NO APTO → el redactor corrige solo los puntos listados, por orden de impacto.
2. Vuelve a 1 (validador) y 2 (rúbrica). Máximo 3 iteraciones.
3. Tras 3 iteraciones sin APTO → entrega con la lista de pendientes a la vista del usuario.
4. Revisión humana obligatoria (no automatizable) si el informe se va a publicar con nombre propio y contiene datos médicos, de menores o afirmaciones sobre conducta: marca `REVISIÓN HUMANA` con el motivo.

## 4. Registro
Añade una línea a `evals/registro.md` (carpeta de trabajo o proyecto): fecha, jugador, estructura, iteraciones, validador, media de la rúbrica, APTO/NO APTO. Sirve para medir el agente con `evals-agente`.
