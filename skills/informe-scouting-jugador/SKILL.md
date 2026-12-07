---
name: informe-scouting-jugador
description: >
  Genera un informe de scouting profesional de un jugador en PDF editorial (portada editorial con nombre y apellido en grande) o en
  formatos cortos (descriptivo, contextualizado, ranking). Esta skill debe usarse cuando el usuario dice
  «hazme el informe de X», «caso de estudio X para el club Y», «informe descriptivo / contextualizado de X»,
  «rehaz o amplía el informe de X», o cuando el orquestador `scouting-completo` encarga la redacción.
metadata:
  version: "0.2.0"
---

# Informe de scouting de jugador

Aplica `reglas-scouting`. Lee la ficha del club con `ficha-club`. Si el encargo es completo (investigación + vídeo + datos), deja que `scouting-completo` orqueste y esta skill haga la redacción.

## Material (en esta skill)
- `references/PROMPT_HTML_INFORMES.md`: sistema de diseño (fijo), componentes y estructuras E1–E6 (variables). Manda sobre la sección 3 de esta skill.
- `references/referencia_E1_ejemplo.html`: plantilla HTML/CSS de referencia con un jugador y un club ficticios (portada + 4 páginas de muestra: decisión, partidos de referencia, encaje, metodología). Copia su CSS y sus componentes, nunca su contenido; el resto de páginas de E1 se construyen con los mismos componentes.
- `scripts/herramientas_informe.py`: `portada <foto|-> cover_bg.jpg` y `render informe.html salida.pdf` (Chrome headless vía Playwright).
- `assets/fonts/`: Libre Baskerville, Playfair y Cormorant (licencia OFL). Cópialas a `fonts/` junto al HTML.
- Metodología: `../reglas-scouting/references/metodologia.md`.

## 1. Entradas
- Obligatorio: nombre del jugador.
- Pregunta solo si falta y no se deduce: club del caso de estudio (por defecto, el de la ficha; si no hay, el club actual del jugador), estructura (por defecto E1), foto (pídela; sin foto, portada sin retrato).
- Opcional: `dossier.md`, `datos.md`, `video.md` de los otros agentes; `eventos.csv` y fotogramas del codificador.

## 2. Investigación (si nadie la ha hecho)
Sigue el agente `investigador-jugador` (o su procedimiento en secuencia): ficha contrastada, estadísticas por corte con fuente, 3–5 partidos de referencia con Consta/Lectura, contexto del club destino, discrepancias y huecos.

## 3. Evaluación con la metodología
- Perfil por posición (subperfil elegido en la ficha) y encaje con la ficha del club: tabla de imprescindibles, deseables y descartantes con estado y evidencia.
- 4 bloques + 3 factores. Notas 1–10 solo con evidencia; si no, «sin evidencia suficiente».
- Veredicto A Fichar / B Seguimiento / C Observar + potencial 1–5 + etiqueta editorial («Seguimiento prioritario, ventana de 12 semanas»). Si las señales están divididas, `consejo-veredicto`.
- Matriz de señales (A FAVOR / RIESGO / NEUTRA / SIN PRUEBA), 4 filtros de decisión medibles y «qué cambiaría el dictamen».
- Variables contextuales: local/visitante, marcador, nivel del rival, estilo, competición.

## 4. Estructura
Por defecto E1 (11 páginas). Si el usuario pide un formato corto: E2 o E3. Ranking: E6. Adapta los títulos a la posición (atacante: «05 / Finalización»). Si hay vídeo, añade o sustituye una página «Lectura de vídeo» con fotogramas anotados y conteos por fase y signo de `eventos.csv` (los conteos deben coincidir con el CSV).

No todos los informes deben ser iguales: el sistema de diseño se mantiene, pero titulares, componentes elegidos y orden interno siguen al jugador (un portero no lleva la misma página 05 que un extremo).

## 5. Construcción
1. Carpeta de trabajo: copia `referencia_E1_ejemplo.html` como `informe.html` y `assets/fonts/*` a `fonts/`.
2. Portada: `python scripts/herramientas_informe.py portada <foto.png> cover_bg.jpg` (o `-` sin foto). Apellidos largos: baja el `font-size` del texto SVG (≤ 6 letras 37 · 7–8 letras 33 · 9 o más 29) para que no se corte. Mantén la composición: «SCOUTING REPORT INDEPENDIENTE», nombre en blanco, apellido en dorado degradado en SVG, columna de datos con línea vertical dorada, franja crema «Caso de estudio: *Club*», lema, mes y año.
3. Reemplaza el contenido página a página; conserva el CSS. Interiores: barra navy, cabecera, etiqueta dorada «NN / Tema», titular serif con verbo, entradilla gris, prosa justificada, callouts, tablas navy, pie con nombre × club, fecha y número.
4. Render: `python scripts/herramientas_informe.py render informe.html INFORME.pdf`.
5. Revisión visual: `pdftoppm -r 60 -png INFORME.pdf p` y mira todas las páginas: nada solapado ni desbordado, sin huecos grandes, portada correcta.

## 6. Control de calidad (obligatorio)
Ejecuta `evaluar-informe`: validador automático + rúbrica. Corrige hasta APTO (máximo 3 iteraciones) o entrega con los fallos pendientes a la vista.

## 7. Entrega
- `INFORME_SCOUTING_<APELLIDO>_<CLUB>_V<n>.pdf` con SendUserFile.
- En el chat: veredicto en 2–3 frases, tabla de datos clave, nota del evaluador y avisos. No repitas el informe.
