# Metodología de scouting del agente

Marco de trabajo del agente. Recoge prácticas habituales del oficio de scouting y análisis, ordenadas para que un agente de IA las aplique. Lo que cambia de un club a otro va en la ficha del club (`ficha-club`), no aquí.

## 1. Principios
- El club define perfiles, no nombres: el scouting ofrece opciones que encajan en un perfil acordado con el entrenador y la dirección deportiva.
- Una observación vale lo que su contexto: rival, marcador, campo, competición y momento de la temporada.
- Lo que se repite en varios partidos y lo confirman varios observadores pesa más que una actuación brillante.
- Dato y vídeo se complementan: el dato dice dónde mirar; el vídeo explica por qué pasa.

## 2. Ciclo de una temporada
| Etapa | Objetivo | Entregables |
|---|---|---|
| **Cantidad / exploración** (inicio de temporada) | Ver mucho y filtrar rápido. Priorizar puestos de necesidad, fin de contrato, jugadores con pocos minutos y cedidos | Hojas de partido, primeros listados por puesto |
| **Calidad / contraste** (mitad de temporada) | Confirmar lo visto: más partidos por jugador, contextos distintos, segundo observador | Listado corto por puesto, informes individuales |
| **Decisión** (final de temporada) | Cruzar perfil, coste, adaptación y necesidades reales de la plantilla | Ranking por puesto, dossier para el entrenador, plan de adaptación |

Ligas por prioridad: **A** (seguimiento continuo), **B** (revisión periódica y fin de contrato), **C** (alertas y revisiones trimestrales).

## 3. Perfiles y atributos
- Cada puesto tiene subperfiles (por ejemplo, lateral defensivo, ofensivo o mixto; delantero de referencia o de movilidad). El club elige el suyo en la ficha.
- Atributos en cuatro bloques:
  - **Técnico-táctico defensivo:** 1x1, defensa del espacio, juego aéreo, defensa de centros, vigilancias, anticipación, presión.
  - **Técnico-táctico ofensivo:** control y pase corto, perfil corporal al recibir, juego bajo presión, pase largo, conducción, regate, centro, remate, desmarques, pie no dominante.
  - **Físico:** velocidad, aceleración, giro, esfuerzos repetidos de alta intensidad, resistencia, fuerza.
  - **Psicológico:** valentía, iniciativa, concentración, comunicación, liderazgo, competitividad, creatividad.
- Y tres factores de decisión: **adaptación**, **condiciones económicas** y **rentabilidad futura**.
- Cada atributo que importe debe tener una definición observable en vídeo. Sin ella no se puede codificar ni comparar entre observadores.

## 4. Observación
- Directo: ve el partido entero, la comunicación y la actitud sin balón; cuesta tiempo y dinero.
- Vídeo: permite repetir, codificar y comparar; pierde parte de lo que pasa lejos del balón.
- Antes de cada partido: alineaciones, situación contractual, rol del jugador, nivel de los dos equipos.
- Durante: notas por acción con minuto, marcador parcial y signo (+ / − / =).
- Variables de contexto que siempre se anotan: local o visitante, marcador, nivel del rival, estilo del rival (iniciativa o espera), competición.

## 5. Valoración
- Notas 1–10 por bloque solo con evidencia suficiente; la escala la fija la ficha del club.
- Veredicto: **A Fichar** (titular en nuestro equipo), **B Seguimiento** (sería uno más de la plantilla), **C Observar** (potencial que vigilar).
- Potencial 1–5 por separado del rendimiento actual.
- Fiabilidad: dos o más partidos en contextos distintos y, si es posible, dos observadores. Si no, decirlo.

## 6. Decisión
- Necesidades de plantilla por línea: quién sigue, quién renueva, dudas, necesidades, cesiones.
- Ranking por puesto con edad, coste, pros, contras, situación contractual, agencia y veredicto.
- Varias opciones por puesto antes de negociar; mínimos y máximos claros.
- Plan de adaptación del fichaje (idioma, vivienda, familia, entorno), siempre como apoyo y nunca como filtro.

## 7. Tipos de informe
| Tipo | Para qué | Estructura (prompt maestro) |
|---|---|---|
| Editorial independiente | Caso de estudio completo, publicable | E1 |
| Descriptivo | Ficha rápida tras observar | E2 |
| Contextualizado | Encaje con el club | E3 |
| Colectivo de rival | Preparar un partido | E4 |
| Seguimiento propio | Rendimiento de la plantilla por líneas | E5 |
| Ranking por puesto | Comparar candidatos para decidir | E6 |
| Videoinforme | Clips rotulados por fase, en positivo y negativo | `videoanalisis-scouting` |

## 8. Datos
- Por 90 solo con muestra suficiente; comparar solo con un grupo de comparación declarado (misma demarcación, liga y temporada, mínimo de minutos).
- Un rendimiento individual depende del equipo: lo que vale en un bloque bajo puede no valer en uno alto.
- Plataformas con licencia (eventos, tracking) solo con la licencia del usuario. Fuentes públicas siempre con corte y enlace.
