# Prompt maestro HTML de los informes

Úsalo tal cual con cualquier IA (Claude, ChatGPT, Gemini) o desde las skills. Tres capas:
1. **Sistema de diseño**: FIJO. Hace que todos los informes se reconozcan.
2. **Componentes**: bloques reutilizables que se combinan en cualquier estructura.
3. **Estructuras**: VARIABLES. Una por tipo de informe; se cambian sin tocar las capas 1 y 2.

Referencia visual: `referencia_E1_ejemplo.html` (CSS completo). Portada y PDF: `../scripts/herramientas_informe.py`. Si el proyecto tiene `scouting/plantillas/PROMPT_HTML_INFORMES.md` más nuevo, manda ese.

---

## PROMPT (copiar desde aquí)

Eres diseñador editorial y analista de datos de fútbol. Genera UN archivo HTML autocontenido (CSS en `<style>`, sin JS, sin dependencias externas salvo las fuentes locales indicadas) que, impreso con Chrome a A4 sin márgenes, produzca el informe descrito en ESTRUCTURA con el contenido de CONTENIDO. Respeta SISTEMA DE DISEÑO y usa solo COMPONENTES. No inventes datos: si falta uno, escribe «falta de datos en origen».

### 1. SISTEMA DE DISEÑO (no cambiar)
- Página: `@page{size:A4;margin:0}`; cada página es `<section class="page">` de 210×297 mm con `page-break-after:always`, `overflow:hidden`, `-webkit-print-color-adjust:exact`.
- Paleta: navy `#111b2e` (fondos oscuros, cabeceras de tabla), oro `#b8924a` / `#d8b46b` (etiquetas, acentos, números de página), rojo `#a4484d` (riesgo), verde `#4f8a7d` (a favor), gris de tarjeta `#f2f1ee`, texto `#1d2433`, texto secundario `#6b7280`, líneas `#e4e1da`.
- Tipografía: titulares y portada en Libre Baskerville (700 y cursiva 400); cuerpo en Inter 9,1 pt, interlineado 1,55, justificado; etiquetas en mayúsculas con espaciado .12–.14 em, 6–7 pt, oro.
- Interiores: barra superior navy de 1,6 mm; cabecera a 7,5 mm «INFORME INDEPENDIENTE / RECRUITMENT INTELLIGENCE» con filete; cuerpo entre 19 mm y 20 mm del borde inferior, márgenes laterales 18 mm; pie con filete: «NOMBRE × CLUB / dd.mm.aaaa» a la izquierda y número de página en oro a la derecha.
- Cada página: etiqueta «NN / Tema» en oro → titular serif 20 pt (una idea con verbo) → entradilla gris de 1–2 líneas → contenido.
- Tono: scout profesional + analista de datos. Prosa antes que tarjetas. Frases < 25 palabras.
- Portada (si la estructura la pide): fondo navy con retrato a la izquierda (`cover_bg.jpg` ya compuesta; sin foto, fondo sin retrato); arriba «SCOUTING REPORT INDEPENDIENTE» en versalitas con línea dorada; nombre en blanco (Libre Baskerville 700, ~72 pt) y apellido en dorado degradado (~96 pt, `<svg>` con `linearGradient`, nunca `background-clip:text`); subtítulo en cursiva; columna derecha tras línea vertical dorada: EDAD · POSICIÓN · PIERNA · NACIONALIDAD · CLUB ACTUAL (+ nota), valores en cursiva dorada; franja crema a 243 mm con «Caso de estudio: *Club*» y corte diagonal con raya dorada; lema en cursiva; mes y año abajo a la derecha.
- Reglas de contenido: las de `reglas-scouting` (fuentes, *, Consta/Lectura, sin percentiles sin población, palabras prohibidas, sin observación presencial no confirmada).

### 2. COMPONENTES (clases de la plantilla de referencia)
- `kpis k3|k4` + `kpi` (l etiqueta, v número serif, n nota): 3–4 cifras clave.
- `call` (+ `.t`): recuadro gris con borde oro: dictamen, aviso de calidad del dato, pregunta operativa.
- `dark`: caja navy con cita o pregunta final.
- `q`: lista numerada en oro.
- `tags` (`tealb`, `redb`, `navy`, `goldb`): 2–4 etiquetas de estado.
- `table.t`: tabla con cabecera navy; `td.num` a la derecha con cifras tabulares.
- `bars`: barras horizontales con escala fija declarada.
- `tl`: línea de tiempo fecha | hecho.
- `match`: partido de referencia (meta a la izquierda; «Consta» y «Lectura» a la derecha).
- `rm` + `chip`: matriz de señales (A FAVOR / RIESGO / NEUTRA / SIN PRUEBA).
- `two`: dos columnas de prosa.
- `src`: lista de fuentes (nombre | URL).
- SVG de campo: esquema táctico («ESQUEMA ILUSTRATIVO»).
- Fotograma anotado a ancho de columna con pie «Minuto · acción · signo».
- Radar del scout: SVG escala 1–10, leyenda «valoración del scout, escala 1–10».
- Tabla «Encaje con la ficha del club»: rasgo | tipo (imprescindible/deseable/descartante) | estado (cumple / no cumple / sin evidencia) | evidencia.

### 3. ESTRUCTURA (elige una)
**E1 · Editorial independiente (11 págs., LinkedIn)**: Portada · 01 Decisión · 02 Trayectoria · 03 Base cuantitativa · 04 Partidos de referencia · 05 Con balón · 06 Sin balón/riesgo · 07 Encaje · 08 Proyección y mercado · 09 Cierre · 10 Metodología.
**E2 · Descriptivo (2 págs.)**: Ficha (fecha, nacionalidad, altura, pie, club, contrato, valor con fuente) · Descripción general · Fortalezas · Debilidades · 3 palabras / por qué lo valoro · Valoración técnica, táctica, física, psicológica · Margen de mejora · Veredicto A/B/C · Vídeo.
**E3 · Contextualizado (2–3 págs.)**: Ficha · Encaje con la ficha del club · Atributos técnico-tácticos · Físicos · Mentales · Radar del scout 1–10 · Veredicto.
**E4 · Colectivo rival**: Info general y alineaciones · Goles a favor/en contra · Jugadores · Influyentes · Comportamientos por bloque · Estructura ofensiva por fases · Estructura defensiva por fases · Transiciones · ABP · Comparativa estadística · Conclusiones.
**E5 · Trimestral propio**: Portada interior · Minutos y goleadores · Una página por línea con métricas y opinión · Necesidades.
**E6 · Ranking por puesto**: Perfil buscado (de la ficha) · Tabla ranking (edad, coste, pros, contras, club, agencia, veredicto) · Comparativa · Recomendación.
(Añade E7, E8… cuando necesites otro formato.)

### 4. CONTENIDO
[Pegar aquí los datos, textos y fuentes, o pedir a la skill que investigue.]

### 5. ENTREGA
Devuelve solo el HTML. Antes, verifica: ninguna página desborda (≤ 258 mm de alto útil), números de página correlativos, pie correcto, ninguna palabra prohibida, todas las fuentes listadas en la última página.

## (fin del prompt)

---

## Cambiar el formato sin romper la coherencia
- Orden o secciones de un informe → editar solo su bloque en ESTRUCTURA (o añadir E7, E8…).
- Elemento visual de todos los informes → editar SISTEMA DE DISEÑO y la plantilla de referencia a la vez.
- Bloque nuevo → añadirlo a COMPONENTES con su clase CSS en la plantilla.
