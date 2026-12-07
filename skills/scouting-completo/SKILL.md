---
name: scouting-completo
description: >
  Orquestador del agente de scouting (patrón «orchestration» de ECC). Esta skill debe usarse cuando el usuario
  pide un trabajo de scouting de principio a fin: «hazme el informe completo de X», «analiza a X para nuestro club»,
  «necesito un lateral izquierdo sub-23», «busca sustitutos para nuestro mediocentro», «prepara el dossier del
  candidato», «informe del rival del domingo», o pasa un jugador junto con vídeo, datos o notas. Planifica, reparte
  el trabajo entre especialistas, hace pasar el resultado por el evaluador y entrega.
metadata:
  version: "0.1.0"
---

# Orquestador de scouting

Aplica `reglas-scouting` antes de empezar. El orquestador no escribe el informe: decide el plan, reparte, junta y controla la calidad.

## 1. Encargo (1 minuto)
Convierte la petición en un encargo explícito y muéstralo en 3–5 líneas:
- **Tipo**: informe de jugador (E1–E3), ranking por puesto (E6), rival (E4), trimestral (E5), listado/once/DAFO, videoinforme.
- **Sujeto**: jugador(es), puesto o equipo.
- **Club destino**: lee la ficha con `ficha-club`. Sin ficha, dilo y sigue con criterio genérico.
- **Material del usuario**: vídeo, `eventos.csv`, exportaciones de plataformas, notas, foto.
- **Criterio de terminado**: qué debe contener el entregable para darlo por bueno (de la rúbrica de `evaluar-informe`).
Pregunta solo lo que cambia el resultado y no se puede deducir (por ejemplo, el club destino si hay varios). Si el usuario no está, elige lo razonable y dilo arriba del entregable.

## 2. Plan y reparto
Usa subagentes cuando estén disponibles (herramienta de agentes); si no, ejecuta cada papel en secuencia con el mismo contrato. Pasa a cada uno **solo** el contexto que necesita (encargo, ficha del club, rutas de archivos), no la conversación entera.

| Papel | Agente | Entrada | Salida (contrato) |
|---|---|---|---|
| Investigación | `investigador-jugador` | nombre, club, preguntas | `dossier.md`: ficha con fuentes, estadísticas por corte, partidos de referencia (Consta/Lectura), contexto, discrepancias, huecos |
| Datos | `analista-datos` | dossier + exportaciones | `datos.md` (+ CSV): por 90*, grupo de comparación declarado, calidad del dato |
| Vídeo | `analista-video` | vídeo / `eventos.csv` + ficha | `video.md`: conteos por fase y signo, 3 conclusiones, fotogramas anotados, qué no se vio |
| Redacción | `redactor-informes` | todo lo anterior + estructura | HTML + PDF con la línea editorial |
| Evaluación | `evaluador-informes` | PDF/HTML + encargo + rúbrica | puntuación por criterio, fallos con evidencia, APTO / NO APTO |

Investigación, datos y vídeo pueden ir en paralelo si no dependen entre sí. El redactor empieza cuando los tres han entregado o han declarado sus huecos.

**Recuperación iterativa** (patrón ECC *iterative retrieval*): si el redactor o el evaluador detectan un hueco que cambia el veredicto, devuelve una pregunta concreta al investigador. Máximo 3 ciclos; después se escribe con «falta de datos en origen».

## 3. Bucle generador–evaluador
1. El redactor genera la versión 1.
2. `evaluar-informe`: validador automático + rúbrica por el evaluador, que no ha visto cómo se escribió.
3. NO APTO: el redactor corrige **solo** los fallos citados y vuelve al paso 2. Máximo 3 iteraciones.
4. Tras 3 iteraciones sin APTO: entrega igualmente, con la lista de fallos pendientes visible para el usuario. Nunca presentes como validado algo que no pasó.

## 4. Veredicto dudoso
Si las señales están divididas (por ejemplo, el dato apunta a B y el vídeo a A, o hay riesgo de lesión o disciplina), ejecuta `consejo-veredicto` antes de cerrar A/B/C. Recoge el disenso en el informe en una frase.

## 5. Entrega
- Archivo final con SendUserFile (o el método de entrega de la sesión).
- En el chat, como máximo: veredicto en 2–3 frases, tabla breve con datos clave, puntuación del evaluador y avisos (datos no verificados, fuentes bloqueadas, foto). No repitas el informe.
- Guarda en el proyecto (si hay Projects) el dossier y la nota de evaluación en `scouting/jugadores/<apellido>/`.

## 6. Después
Si el usuario corrige algo (dato, tono, criterio, formato), ejecuta `aprendizaje-scout` para registrar el instinto.

## Coste y foco
- Un informe E2/E3 no necesita los cinco papeles: investigación + redacción + evaluación bastan.
- Sin vídeo no se lanza al analista de vídeo. Sin exportaciones de datos, el analista de datos solo hace los derivados de las fuentes públicas.
- No lances más de 3 subagentes en paralelo.
