# Agente Scouting Pro · v0.8.0

Agente de IA para scouting y análisis de fútbol (jugadores, equipos, rivales, posiciones, sistemas y deficiencias), con vídeo y datos. Funciona como un departamento digital: investiga, analiza datos y vídeo, redacta informes editoriales en PDF, los somete a un evaluador estricto y aprende de las correcciones del scout.

> Software propietario. Uso sujeto a [LICENSE](LICENSE). Componentes de terceros en [NOTICE.md](NOTICE.md).

## Instalación (Claude Code)

Requisito: acceso de lectura a este repositorio privado con tu cuenta de GitHub.

```
/plugin marketplace add moya2025/agente-scouting-pro
/plugin install agente-scouting@scouting-pro
```

Para actualizar: `/plugin marketplace update scouting-pro`.

En Claude (escritorio o web), también se puede instalar el archivo `.plugin` que se entrega con la compra.

## Primeros pasos
1. **«Configura mi club»**: crea la ficha de requerimientos (modelo de juego, perfiles por posición, escala A/B/C, condiciones de la búsqueda). Hay un ejemplo completo con un club ficticio.
2. **«Informe descriptivo de <jugador>»**: primer informe corto, con validador y rúbrica.
3. **«Dame el codificador»**: kit para codificar un partido propio y convertirlo en clips y videoinforme.
4. **«Informe completo de <jugador> para mi club»**: el flujo entero con todos los especialistas.

## Arquitectura

| Pieza | Función | Dónde |
|---|---|---|
| Reglas | Veracidad, fuentes, privacidad, derechos, estilo | `skills/reglas-scouting` |
| Memoria | Ficha de requerimientos del club + botonera del codificador | `skills/ficha-club` |
| Especialistas | Investigador, analista de datos, analista de vídeo, redactor, evaluador | `agents/` |
| Orquestador | Encargo → reparto → hasta 3 ciclos de preguntas → entrega | `skills/scouting-completo` |
| Generador–evaluador | El evaluador no ve la conversación; rúbrica de 8 criterios; hasta 3 iteraciones | `skills/evaluar-informe` |
| Consejo | Escéptico, pragmático y crítico ante un veredicto dudoso | `skills/consejo-veredicto` |
| Evals | 10 casos de capacidad (pass@k) + regresión automática (pass^k) | `skills/evals-agente` |
| Aprendizaje | Correcciones → instintos con confianza → propuesta de regla | `skills/aprendizaje-scout` |

Inspirada en los patrones de ECC (Everything Claude Code, MIT). Ver NOTICE.md.

## Skills (27)

| Área | Skill | Se activa con… |
|---|---|---|
| Base | `reglas-scouting` | siempre, antes de cualquier trabajo |
| Base | `ficha-club` | «configura mi club», «modelo de juego», «perfil del lateral» |
| Orquestación | `scouting-completo` | «informe completo de X», «necesito un lateral sub-23» |
| Proceso | `fase-cantidad` | planificar partidos, hojas de partido, primer filtro, 10 por puesto |
| Proceso | `fase-calidad` | contrastar, cruzar scouts, fiabilidad, lista corta |
| Proceso | `seguimiento-jugador` | «sigue a X», «actualiza el seguimiento», parte mensual |
| Jugador | `investigacion-jugador` | «investiga a X», ficha y estadísticas con fuentes |
| Jugador | `analisis-individual` | «evalúa a X», fortalezas, debilidades y veredicto |
| Jugador | `perfil-persona` | trayectoria, carácter, adaptación, lesiones públicas |
| Jugador | `talento-cantera` | jóvenes, maduración, edad relativa, biobanding |
| Jugador | `contexto-observacion` | variables de partido, equipo y liga |
| Equipo | `analisis-rival` | informe del rival, goles por carril, ABP, plan |
| Equipo | `once-ideal` | once de la jornada o del mes, plantilla fantasma |
| Equipo | `departamento-scouting` | listados, DAFO, ranking, trimestral |
| Datos | `datos-plataformas` | exportaciones de Wyscout, FBref, BeSoccer Pro; por 90, cuadrantes, radar, similares |
| Datos | `conectores-fuentes` | fuentes gratuitas (StatsBomb, OpenFootball, Football-Data, ClubElo, API-Football, Kaggle, SoccerNet): sin conexión por defecto, pide permiso, caché, base de 69 ligas y extracción diaria programable |
| Juego | `conocimiento-juego` | posiciones, roles, sistemas, principios, técnica y catálogo de deficiencias (síntoma → dato → causa → corrección) |
| Equipos | `analisis-equipo` | cualquier equipo frente a su liga: señales y fortalezas con evidencia, tramos de goles, sistemas, plan de mejora |
| Datos | `integracion-fuentes` | varias fuentes: ID propio, cruce de nombres y dorsales, unidades y coordenadas comunes |
| Datos | `excel-scouting` | libro del departamento con base de datos, control, once, goles, seguimiento |
| Datos | `powerbi-scouting` | modelo en estrella, medidas DAX, cuadro de mando |
| Vídeo | `videoanalisis-scouting` | vídeo o `eventos.csv`, codificador, marca libre (M), clips, videoinforme |
| Vídeo | `observacion-sistematica` | instrumento de criterios y categorías, kappa entre observadores |
| Informes | `informe-scouting-jugador` | informes E1–E6 en PDF editorial |
| Calidad | `evaluar-informe` | revisar un informe antes de entregarlo |
| Calidad | `consejo-veredicto` | «¿lo fichamos?», señales divididas |
| Calidad | `aprendizaje-scout` | correcciones del usuario |
| Calidad | `evals-agente` | «pasa los tests», medir el agente |
| Formación | `ingesta-clases` | vídeos o PDF de un curso → apuntes y mejoras del agente |
| Evolución | `evolucionar-agente` | «a partir de ahora…», «cambia…»: propone, dibuja el cambio y solo lo aplica si dices SÍ |

## Personalizar
- **Sin programar**: pide el cambio con tus palabras («ahora jugamos 3-5-2», «mínimo 600 minutos»). La skill `evolucionar-agente` lo interpreta, dibuja el antes y el después, enseña las diferencias y solo aplica si respondes SÍ (con copia de seguridad, registro y opción de deshacer).
- **Parámetros**: `config/parametros.json` trae los valores por defecto; tu club los cambia en `club/parametros.json` dentro de tu carpeta de trabajo (manda sobre los de por defecto y sobrevive a las actualizaciones).
- **Ficha del club**: todo lo que cambia de un club a otro.
- **Libro de estilo y términos ocultos**: `skills/evaluar-informe/scripts/config_validador.json`.
- **Estructuras de informe**: `skills/informe-scouting-jugador/references/PROMPT_HTML_INFORMES.md` (E1–E6; añade E7…).

## Requisitos de los scripts
Python 3.10+, ffmpeg (clips), poppler-utils (`pdftotext`, `pdftoppm`) y Playwright con Chromium (PDF y test del codificador). Sin ellos, las skills funcionan y los tests correspondientes salen como OMITIDA.

Comprobar la instalación: `python skills/evals-agente/scripts/regresion.py` (R1–R8).

Manual técnico completo (mapa conceptual, flujos, instalación local, ejecución manual de cada skill): [docs/MANUAL_TECNICO.md](docs/MANUAL_TECNICO.md).

Python: `pip install pandas openpyxl matplotlib playwright` y `playwright install chromium`.

## Límites
Un agente de IA puede equivocarse. Los informes declaran sus fuentes y sus límites, pero una persona debe revisarlos antes de tomar decisiones deportivas o económicas, y antes de publicar imágenes, vídeos o datos de terceros.
