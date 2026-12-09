---
name: departamento-scouting
description: >
  Hace el trabajo de un departamento de scouting y análisis: hojas de partido, onces ideales, listados por puesto,
  cruces de fiabilidad, plantilla fantasma, DAFO, ranking de candidatos, informes de rival y trimestrales. Esta skill
  debe usarse cuando el usuario pide «once ideal de la jornada», «listado de 10 laterales», «plantilla fantasma»,
  «DAFO del club», «informe del rival», «informe trimestral», «hoja de partido» o «ranking de candidatos».
metadata:
  version: "0.4.0"
---


# Departamento de scouting y análisis

Cubre todo lo que hace un scout/analista fuera del informe editorial de un jugador (eso es `informe-scouting-jugador`) y del vídeo (eso es `videoanalisis-scouting`). Aplica `reglas-scouting` y lee la ficha del club con `ficha-club` (perfiles, escala A/B/C, condiciones de la búsqueda). Marco: `../reglas-scouting/references/metodologia.md` (o la versión más nueva del curso en el proyecto). Lenguaje común: mismos indicadores y terminología en todos los entregables.

## Reglas comunes
- No inventar jugadores, cifras ni observaciones; cada dato con fuente, competición y corte. Los datos de la base propia del usuario se citan como «base propia» (sin nombrar al proveedor si el usuario lo pide). Sin dato: «falta de datos en origen».
- Nunca «aporte/aportar», «cohorte» (usar «grupo de comparación») ni «sin evaluar».
- Los modelos propios del usuario (encaje por rol, similitud) sirven de apoyo cuantitativo; ninguna nota externa (p. ej. ratings de webs) sustituye la valoración propia.
- Formato: tablas que se rellenan o filtran → hoja de cálculo (tipo Sheets si está disponible; .xlsx si lo pide); informes para leer o presentar → PDF con la línea gráfica de los informes (navy #111b2e, oro #b8924a, Libre Baskerville + Inter) con `informe-scouting-jugador` (estructuras E4–E6 de su prompt maestro).

## 1. Fase de cantidad
- **Hoja de scouting de partido:** categoría, competición, jornada, fecha, local/visitante, resultado; mínimo 4 jugadores por partido con equipo, dorsal, nombre, año, pierna, posición habitual y otras, valoración **A Fichar / B Seguimiento / C Observar**, nota 0–10 por técnica, táctica, física, psicológica y personalidad, observaciones.
- **Búsquedas:** fin de contrato, pocos minutos, cedidos, situaciones especiales, posiciones de necesidad.
- **Once ideal** por competición y mes; **listado de 10 candidatos por puesto**; control de partidos visionados por scout; distribución de ligas A/B/C con frecuencia de seguimiento.
- Base de datos de jugadores observados (una fila por jugador y observación, nunca sobrescribir).

## 2. Fase de calidad
- Matriz de cruces: jugador × scout × contexto (local/visitante, rival fuerte/débil, selección, momento de temporada). Objetivo 6–7 visionados por jugador, al menos uno en directo.
- Fiabilidad: consistencia intraobservador (mismo scout, varios partidos) e interobservador (varios scouts); señala discrepancias > 2 puntos en una misma escala.
- Variables contextuales registradas en cada observación.
- Definición del jugador: perfil físico (anatomía, esfuerzos, lesiones), técnico-táctico (atributos por posición de la metodología), psicológico (idioma, adaptación, carácter, relación con su club, formación) y económico (contrato, traspaso, liga de procedencia, sueldo, rentabilidad futura, líneas de sucesión). «La otra info»: académica, estado madurativo, familia, entorno, representante, entrenadores de formación.
- Salida: listado validado de 15–20 por puesto.

## 3. Fase de decisión
- **Plantilla fantasma:** cada jugador propio con estado SIGUE / RENOVAR / DUDA / NECESIDAD / CEDER, edad, contrato, minutos, rendimiento; necesidades por línea y perfil (lateral ofensivo, central posicional, mediocentro stopper…).
- **Perfil del jugador del club por posición:** 4–6 rasgos clave alineados con el modelo de juego.
- **Ranking de candidatos por puesto:** jugador (edad), coste estimado, pros, contras, club, agencia, veredicto, enlace a informe y vídeo. Del departamento al entrenador en 3 fases: 15 por posición → candidatos del perfil elegido → negociación.
- **Comparativa:** radar del scout (1–10) o métricas por 90 frente a un grupo de comparación definido (misma demarcación y liga, mínimo de minutos explícito). Nunca radares sin población declarada.
- Negociación y adaptación: varias opciones por puesto, mínimos/máximos, plan de adaptación (idioma, ciudad, familia, presentación).

## 4. Informes de rival
- **Colectivo:** información general (contexto, altas/bajas, alineaciones de las últimas jornadas), goles a favor y en contra (directo/combinativo, transiciones, carriles, tipo de asistencia, minutos), descripción de jugadores (altura, pie, edad, + / −), jugadores influyentes y decisivos, comportamientos por bloque alto/medio/bajo, estructura ofensiva y defensiva por fases (saque de meta, inicio, creación, finalización, transiciones, defensa de área), ABP ofensiva y defensiva, comparativa estadística partido vs media de liga, conclusiones de ataque y defensa.
- **Individual rival:** ficha y descripción por jugador con fortalezas y debilidades accionables para el entrenador.
- Con vídeo: pasar por `videoanalisis-scouting` para clips por fase.

## 5. Seguimiento propio
- **Informe trimestral de rendimiento** por posición: minutos, goles/asistencias, balones perdidos/recuperados, duelos, pases, métricas clave de la posición, opinión personal de 3–4 líneas y estado (SIGUE/RENOVAR…).
- Seguimiento individual: evolución entre cortes, comparativa con compañeros de puesto, sociedades (rendimiento con distintos compañeros).
- Cantera: saltos de promoción, estado madurativo como ayuda, comunicación con familias.

## 6. Informes cortos de jugador
- **Descriptivo (1–2 págs.):** datos, descripción general, fortalezas, debilidades, 3 palabras, por qué lo valoro, valoración técnica/táctica/física/psicológica, margen de mejora, veredicto, valor de mercado (con fuente y fecha), enlace a vídeo.
- **Contextualizado:** adaptación al modelo de juego y al club, atributos técnico-tácticos, físicos y mentales en prosa y radar 1–10 del scout.
- Si Mariano quiere la versión completa para publicar → `informe-scouting-jugador`.

## 7. DAFO
- **DAFO del propio departamento** (al final de temporada): cobertura en directo, calidad y completitud de los informes, uso de recursos, centralización de la información, comunicación, organización por ligas.
- DAFO del club (bloque 1 de la ficha) o de un rival: cada punto con evidencia (dato, partido o fuente) y una implicación para la búsqueda o el plan de partido. Sin evidencia, se marca como hipótesis.

## 8. Calidad
- Todo entregable para leer pasa por `evaluar-informe`. Las tablas se comprueban con el validador (sin palabras prohibidas, fuentes presentes).
- Decisiones de ranking con señales divididas: `consejo-veredicto`.

## 9. Rutinas
Si Mariano lo pide, propone tareas programadas (control semanal de partidos, once ideal mensual, informe trimestral) con las herramientas de programación de la sesión; no las crees sin que lo pida.
## 10. Auditoría del proceso (cada temporada)
- Qué jugadores se incorporaron en cada categoría y **de dónde vienen** (club afiliado o no, liga).
- Cuántos fichajes salieron de una **historia completa propia** (del primer informe a la firma) y cuántos de **ofrecimientos de agentes**. Si dominan los ofrecimientos, el proceso no está funcionando.
- Qué herramientas y fuentes produjeron candidatos que llegaron a la lista corta.
- **Supervisión semanal**: partidos vistos por scout y semana, categorías más y menos vistas, equipos sin cubrir (hoja Control de partidos de `excel-scouting`).
- Salida: informe de 1–2 páginas con cifras, DAFO del departamento y 3 cambios para la temporada siguiente.

## 11. Roles (para repartir el trabajo del agente)
- **Director deportivo**: decide y negocia; recibe síntesis y opciones.
- **Secretario técnico**: filtra, organiza y sintetiza la información para el DD; domina el software y lee los datos.
- **Scout**: conocimiento del juego, intuición con experiencia, detectar encaje con lo que el club necesita; discreción y lealtad.
El agente adapta el formato al destinatario: síntesis y opciones para el DD, tablas y datos para la secretaría técnica, hojas de partido para el scout.
