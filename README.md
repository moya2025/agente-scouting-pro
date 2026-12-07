# Agente Scouting Pro · v0.2.0

Agente de IA para scouting y análisis de vídeo y datos en fútbol. Funciona como un departamento digital: investiga, analiza datos y vídeo, redacta informes editoriales en PDF, los somete a un evaluador estricto y aprende de las correcciones del scout.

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

## Skills

| Skill | Se activa con… |
|---|---|
| `scouting-completo` | «informe completo de X», «necesito un lateral sub-23», «dossier del candidato» |
| `informe-scouting-jugador` | «informe de X», «descriptivo / contextualizado», «caso de estudio X para Y» |
| `departamento-scouting` | once ideal, listados, plantilla fantasma, DAFO, rival, trimestral, ranking |
| `videoanalisis-scouting` | un vídeo o `eventos.csv`, «dame el codificador», «videoinforme», «revisar propuestas IA» |
| `ficha-club` | «configura mi club», «modelo de juego», «perfil del lateral» |
| `evaluar-informe` | al terminar cualquier informe; «revisa / evalúa este informe» |
| `consejo-veredicto` | «¿lo fichamos?», «¿A o B?», señales divididas |
| `aprendizaje-scout` | correcciones del usuario, «qué has aprendido» |
| `evals-agente` | «evalúa el agente», «pasa los tests», antes de cambiar una skill |
| `reglas-scouting` | siempre, antes de cualquier trabajo de scouting |

## Personalizar
- **Ficha del club**: todo lo que cambia de un club a otro.
- **Libro de estilo y términos ocultos**: `skills/evaluar-informe/scripts/config_validador.json`.
- **Estructuras de informe**: `skills/informe-scouting-jugador/references/PROMPT_HTML_INFORMES.md` (E1–E6; añade E7…).

## Requisitos de los scripts
Python 3.10+, ffmpeg (clips), poppler-utils (`pdftotext`, `pdftoppm`) y Playwright con Chromium (PDF y test del codificador). Sin ellos, las skills funcionan y los tests correspondientes salen como OMITIDA.

Comprobar la instalación: `python skills/evals-agente/scripts/regresion.py`.

## Límites
Un agente de IA puede equivocarse. Los informes declaran sus fuentes y sus límites, pero una persona debe revisarlos antes de tomar decisiones deportivas o económicas, y antes de publicar imágenes, vídeos o datos de terceros.
