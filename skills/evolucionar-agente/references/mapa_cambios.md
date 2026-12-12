# Mapa de cambios: qué se toca para cada tipo de directriz

| Quiero cambiar… | Archivo | Nivel | Lo leen |
|---|---|---|---|
| Mínimo de minutos, kappa mínimo | `club/parametros.json` → `datos.*` (por defecto `config/parametros.json`) | 1 | normalizar_exportacion.py, datos-plataformas, powerbi-scouting, observacion-sistematica |
| Umbrales de cruce y medidas del campo | `club/parametros.json` → `integracion.*` | 1 | cruzar_jugadores.py, unificar_coordenadas.py |
| Escala, veredictos, potencial, conclusiones | `club/parametros.json` → `valoracion.*` + plantillas | 1–2 | todas las skills de evaluación, excel_scouting.py, informes |
| Iteraciones del evaluador, ciclos de investigación, visionados mínimos | `club/parametros.json` → `proceso.*` | 1 | scouting-completo, fase-calidad |
| Sistema, modelo de juego, perfiles por puesto, imprescindibles | `club/ficha_club.md` | 1 | analisis-individual, fase-cantidad, once-ideal, informes |
| Teclas del codificador | `club/botonera_club.json` | 1 | videoanalisis-scouting (CODIFICADOR.html) |
| Palabras prohibidas, términos ocultos | `skills/evaluar-informe/scripts/config_validador.json` | 2 | validar_informe.py |
| Reglas de estilo y proceso | `skills/reglas-scouting/SKILL.md` §4–5 (las §1–3 no se relajan) | 2 | todas |
| Estructura de informes E1–E8 | `skills/informe-scouting-jugador/references/PROMPT_HTML_INFORMES.md` | 2 | redactor-informes, evaluar-informe |
| Rúbrica del evaluador | `skills/evaluar-informe/references/rubrica.md` | 2 | evaluador-informes |
| Métricas y cálculos | `skills/datos-plataformas/scripts/*.py` | 3 | analista-datos |
| Nueva skill | `skills/<nombre>/SKILL.md` (+ scripts) y mapa en `scouting-completo` | 3 | orquestador |

Orden de preferencia: parámetro → ficha → texto de skill → script → skill nueva.
