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

## 0. Mapa de skills (a quién llamar)
| Petición | Skill |
|---|---|
| Configurar club, modelo de juego, perfiles | `ficha-club` |
| Ver mucho y filtrar, hojas de partido, control de visionados | `fase-cantidad` |
| Contrastar, cruzar scouts, fiabilidad, lista corta | `fase-calidad` |
| Ficha, estadísticas y partidos de un jugador | `investigacion-jugador` |
| Juicio técnico-táctico-físico-psicológico y veredicto | `analisis-individual` |
| La persona: trayectoria, carácter, adaptación, lesiones públicas | `perfil-persona` |
| Jóvenes, maduración, edad relativa, cantera | `talento-cantera` |
| Contexto de partido, equipo y liga | `contexto-observacion` |
| Seguir a un jugador durante meses, parte mensual | `seguimiento-jugador` |
| Exportaciones, por 90, cuadrantes, radar, similares | `datos-plataformas` |
| Conectarse a fuentes gratuitas, caché, base de ligas | `conectores-fuentes` (sin conexión por defecto; pide permiso) |
| Varias fuentes: IDs, nombres, unidades, coordenadas | `integracion-fuentes` |
| Vídeo: codificar, marcas libres, clips, videoinforme | `videoanalisis-scouting` |
| Instrumento de observación y concordancia | `observacion-sistematica` |
| Rival: fases, goles por carril, ABP, plan | `analisis-rival` |
| Equipo propio o ajeno sin fichaje: cómo juega, puntos fuertes y débiles frente a su liga | `analisis-equipo` |
| Conceptos, posiciones, sistemas, técnica y catálogo de deficiencias | `conocimiento-juego` |
| Once ideal, plantilla fantasma | `once-ideal` |
| Listados, DAFO, ranking, trimestral | `departamento-scouting` |
| Excel del departamento | `excel-scouting` |
| Cuadro de mando | `powerbi-scouting` |
| Redactar y maquetar informes | `informe-scouting-jugador` |
| Control de calidad del dato (antes de redactar) | `control-calidad-datos` |
| Control de calidad del informe | `evaluar-informe` · decisiones dudosas `consejo-veredicto` |
| Correcciones del usuario | `aprendizaje-scout` · medir el agente `evals-agente` |
| Material de un curso o clase | `ingesta-clases` |
| Cambiar el agente (directrices, parámetros, skills) | `evolucionar-agente` (propone; aplica solo con SÍ) |

## 1. Encargo (1 minuto)
Convierte la petición en un encargo explícito y muéstralo en 3–5 líneas:
- **Tipo**: informe de jugador (E1–E3), ranking por puesto (E6), rival (E4), trimestral (E5), listado/once/DAFO, videoinforme.
- **Sujeto**: jugador(es), puesto o equipo.
- **Club destino**: lee la ficha con `ficha-club`. Sin ficha, dilo y sigue con criterio genérico.
- **Material del usuario**: vídeo, `eventos.csv`, exportaciones de plataformas, notas, foto.
- **Datos que faltan**: `conectores-fuentes` → `plan-liga` (sin red) dice qué falta en la caché. Si hay que descargar, pregunta una sola vez «¿Me conecto a …?» junto con el encargo; sin sí, se trabaja con lo que hay.
- **Criterio de terminado**: qué debe contener el entregable para darlo por bueno (de la rúbrica de `evaluar-informe`).
Pregunta solo lo que cambia el resultado y no se puede deducir (por ejemplo, el club destino si hay varios). Si el usuario no está, elige lo razonable y dilo arriba del entregable.

## 1.1 Puerta de datos obligatoria
Para radar diario, informes definitivos de jugadores y portfolio, ejecuta `control-calidad-datos` con la política acordada, base y manifiesto reales. Si falta política, hay fuentes obligatorias sin cobertura, datos obsoletos o métricas sin validar, detén la redacción: entrega solo estado y tareas de recarga. DATOS_APTOS no sustituye la resolución de identidad, la comprobación de los datos por posición, la valoración humana ni la evaluación independiente. No usar IA externa como fallback sin autorización.

## 2. Plan y reparto
Usa subagentes cuando estén disponibles (herramienta de agentes); si no, ejecuta cada papel en secuencia con el mismo contrato. Pasa a cada uno **solo** el contexto que necesita (encargo, ficha del club, rutas de archivos), no la conversación entera.

| Papel | Agente | Entrada | Salida (contrato) |
|---|---|---|---|
| Investigación | `investigador-jugador` (skill `investigacion-jugador`) | nombre, club, preguntas | `dossier.md`: ficha con fuentes, estadísticas por corte, partidos de referencia (Consta/Lectura), contexto, discrepancias, huecos |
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
4. Tras 3 iteraciones sin APTO: no entregar como informe definitivo ni incorporar al portfolio. Entrega solo el diagnóstico de fallos y, si el usuario lo pide, un borrador marcado NO APTO.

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
