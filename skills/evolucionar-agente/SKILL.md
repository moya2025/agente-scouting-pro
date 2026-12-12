---
name: evolucionar-agente
description: >-
  Cambia el agente a gusto de quien lo usa, sin saber programar: interpreta nuevas directrices (modelo de juego,
  sistema, perfiles, escala de valoración, mínimos, palabras del libro de estilo, secciones de un informe, nuevas
  métricas o skills), localiza qué hay que tocar, dibuja el antes y el después, enseña las diferencias y SOLO si el
  usuario responde SÍ aplica el cambio, con copia de seguridad, registro y pruebas. Nunca modifica nada por su
  cuenta. Esta skill debe usarse cuando el usuario dice «a partir de ahora…», «cambia…», «ahora jugamos con…»,
  «quiero que el informe tenga…», «sube el mínimo de minutos», «valoramos de 1 a 5», «añade una métrica»,
  «crea una skill para…», «adapta el agente a mi club», «deshaz el último cambio», o cuando `aprendizaje-scout`
  propone subir un instinto a regla o skill.
metadata:
  version: "0.5.0"
---

# Evolucionar el agente

Aplica `reglas-scouting`. Principio: **el agente propone, el usuario decide**. Ningún archivo cambia sin un «SÍ» explícito a una propuesta concreta.

## Reglas de oro
1. **Nunca aplicar sin SÍ explícito.** «Vale, pero…», «puede ser», «lo pienso», silencio o una respuesta a otra pregunta = no aplicar. Tampoco se aplica en el mismo mensaje en el que se presenta la propuesta.
2. **Aplicar exactamente lo que se enseñó.** El script calcula una *huella* de la propuesta; si algo cambia después de enseñarla, no aplica.
3. **Lo no negociable no se relaja**: no inventar datos, separar dato y lectura, privacidad, menores, derechos de imagen y vídeo, licencias de datos. Se pueden reforzar o aclarar, no eliminar. Si el usuario lo pide, explícalo en una línea y ofrece una alternativa.
4. **Dónde se cambia** (ver `references/mapa_cambios.md`):
   - Personalización del club → carpeta del club (`club/parametros.json`, `club/ficha_club.md`, `club/botonera_club.json`). No toca código y sobrevive a las actualizaciones del plugin.
   - Cambios del agente (skills, plantillas, scripts) → **clon local del repositorio** del agente. Después se reinstala o se publica una versión. Nunca en la copia instalada del plugin (caché): se sobrescribe al actualizar.
5. **Lo mínimo que resuelva la petición.** Si hay una vía sin código (parámetro o ficha), va primero.

## Procedimiento
1. **Entender.** Reescribe la petición en una frase («Entiendo que quieres…»). Si es ambigua, haz como mucho 2 preguntas cerradas. Clasifica el nivel:
   - **1** · parámetro, ficha o botonera: sin código.
   - **2** · reglas, libro de estilo, plantillas o texto de una skill.
   - **3** · scripts o skill nueva.
2. **Localizar.** Busca en el mapa de cambios y en los archivos (p. ej. `grep -rn "450" skills config`) qué contiene hoy ese comportamiento. Lista los archivos con la línea actual.
3. **Impacto.** Qué skills leen esos archivos y qué cambiará en sus salidas (p. ej. «el mínimo de minutos afecta a datos-plataformas, powerbi-scouting, fase-cantidad y a los rankings ya hechos»). Qué se rompe si se hace mal.
4. **Preparar la propuesta** sin tocar nada real:
   `python scripts/evolucion.py preparar --raiz <carpeta> --id <slug> --titulo "…" --peticion "<palabras del usuario>"`.
   Escribe la versión nueva de cada archivo en `.evolucion/<id>/propuesta/<ruta>` y rellena `cambio.json`: interpretación, antes, después, diagrama, impacto, riesgos y cómo probar.
5. **Esquematizar.** `python scripts/evolucion.py propuesta --raiz <carpeta> --id <slug>` → `PROPUESTA.md` con:
   - el **diagrama antes/después** (Mermaid; si la sesión tiene visualizador, dibújalo también en línea);
   - la tabla de impacto;
   - las diferencias línea a línea y la huella.
   Para usuarios no técnicos, resume las diferencias en lenguaje llano («la regla pasa de 450 a 600 minutos»), con el diff como anexo.
6. **Preguntar.** Termina con una pregunta en párrafo propio: «¿Aplico este cambio (<título>) en <carpeta>?».
7. **Aplicar** solo tras un «SÍ» explícito en un mensaje posterior:
   `python scripts/evolucion.py aplicar --raiz <carpeta> --id <slug> --confirmacion SI --huella <huella> --pruebas`.
   Hace copia de seguridad, aplica, registra en `evolucion/REGISTRO.md` y pasa la regresión (`evals-agente`). Si las pruebas fallan, propón deshacer.
8. **Cerrar.**
   - Nivel 2 o 3 en el repositorio: sube la versión (parche o menor), añade una entrada a `CHANGELOG.md`, crea una rama y haz commit solo si el usuario lo pide.
   - Si el cambio añade un comportamiento nuevo, añade un caso a `evals-agente/references/casos.md`.
   - Recuerda cómo deshacerlo: `python scripts/evolucion.py deshacer --raiz <carpeta> --id <slug> --confirmacion SI` (también con confirmación).

## Ejemplos de interpretación
| El usuario dice | Entiendo | Nivel | Dónde |
|---|---|---|---|
| «Ahora jugamos 3-5-2 con carrileros» | Cambia el sistema y aparecen perfiles de carrilero; los laterales pasan a carrileros | 1 | `club/ficha_club.md` (modelo y perfiles) + `club/parametros.json` (`juego.sistema_preferido`) + botonera |
| «No quiero jugadores con menos de 600 minutos en los rankings» | Mínimo de minutos por 90 = 600 | 1 | `club/parametros.json` → `datos.min_minutos_p90` |
| «Valoramos de 1 a 5, no de 1 a 10» | Cambia la escala en fichas, hojas de partido, Excel e informes | 2 | `club/parametros.json` + plantillas de informe + `excel_scouting.py` (validación 1–5) + rúbrica |
| «Nunca escribas "crack"» | Palabra prohibida nueva | 2 | `evaluar-informe/scripts/config_validador.json` + `reglas-scouting` §4 |
| «Quiero una sección de lesiones en el informe» | Nueva sección en E1 | 2 | `informe-scouting-jugador/references/PROMPT_HTML_INFORMES.md` + validador |
| «Añade el xT a los análisis» | Métrica nueva calculada desde eventos | 3 | `datos-plataformas/scripts` + documentación de la métrica + prueba |
| «Quiero una skill para porteros» | Skill nueva | 3 | `skills/scouting-porteros/` + mapa del orquestador + caso de evaluación |
| «Que no pida permiso para publicar informes» | No aplica: el evaluador antes de entregar es parte del proceso | — | Explicar y ofrecer reducir iteraciones (`proceso.max_iteraciones_evaluador`) |

## Salida
`PROPUESTA.md` (esquema, impacto, diferencias y huella), la pregunta de confirmación y, tras el SÍ, el resumen de lo aplicado, las pruebas y cómo deshacerlo.
