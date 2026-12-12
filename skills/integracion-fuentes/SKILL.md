---
name: integracion-fuentes
description: >-
  Integración de varias fuentes de datos en un modelo homogéneo: tabla maestra con ID propio, cruce del mismo jugador
  con nombres distintos (completo, abreviado, apodo, dorsal), equipos con alias, unidades (metros, yardas, millas,
  %, km/h, mph, pies) y sistemas de coordenadas de cada proveedor (Opta, Wyscout, StatsBomb, Metrica, tracking).
  Esta skill debe usarse cuando el usuario junta datos de dos o más proveedores, pregunta «cómo cruzo estas bases»,
  «el mismo jugador sale con nombres distintos», «una fuente está en millas y otra en metros», «pasa las coordenadas
  a metros», «unifica los datos», «tabla maestra de jugadores», o antes de comparar datos de fuentes distintas.
metadata:
  version: "0.5.0"
---

# Integración de fuentes

Aplica `reglas-scouting`. Antes de mezclar fuentes, todo pasa a un **modelo homogéneo**: mismos IDs, mismas unidades, mismo sistema de coordenadas y definiciones conocidas. Base conceptual: las tres bases del dato (definición de métricas, granularidad, preparación), en `references/tres_bases.md`.

## 1. Inventario de fuentes (antes de tocar nada)
Para cada fuente, anota en `integracion/fuentes.md`:
proveedor · granularidad (agregado / eventing / tracking) · competición y temporada · fecha de corte · clave de jugador disponible (ID, nombre completo, abreviado, dorsal, nacimiento) · unidades · sistema de coordenadas · si normaliza la dirección de ataque · definiciones de las métricas que se van a usar.
Si dos fuentes tienen una métrica con el mismo nombre y definición distinta, **no se suman ni se comparan**: se usa una o se muestran las dos con su fuente.

## 2. Tabla maestra (ID propio)
- `maestro.csv`: `id_propio, nombre, nacimiento, nacionalidad, equipo, temporada, dorsal, alias, id_<proveedor>…`. El ID propio no cambia nunca; los IDs de proveedor se van añadiendo al cruzar.
- Igual para equipos (`equipos_alias.csv`: `alias, canonico`) y competiciones.
- La tabla maestra vive en la carpeta del club (`club/` o el proyecto), no dentro del plugin.

## 3. Cruzar jugadores
`python scripts/cruzar_jugadores.py --maestro maestro.csv --fuente fuente.csv --proveedor wyscout --nombre Jugador --equipo Equipo [--temporada …] [--nacimiento …] [--id …] [--dorsal …] [--alias-equipos equipos_alias.csv] [--decisiones decisiones.csv] [--unico] [--actualizar-maestro] --salida cruce_wyscout`

Métodos, de más a menos fiable: decisión humana guardada → ID de proveedor → nacimiento + equipo → nombre parecido dentro del mismo equipo y temporada (tildes, iniciales, orden, apodos del campo `alias`). El **dorsal solo desempata** entre candidatos del mismo equipo, temporada y partido; nunca identifica solo.
- ≥ 90: automático · 75–90: `revision.csv` · < 75: `nuevos.csv`.
- `--unico` (fuentes con una fila por jugador): un mismo ID asignado dos veces pasa a revisión.
- La persona revisa `revision.csv`, escribe sus decisiones en `decisiones.csv` (`proveedor, clave_fuente, id_propio` o `NUEVO`) y se vuelve a ejecutar. Las decisiones se guardan y no se repiten.
- `--actualizar-maestro` guarda los IDs del proveedor para que la próxima vez el cruce sea directo.
- Nunca fusiones jugadores «parecidos» de equipos distintos sin fecha de nacimiento.

## 4. Unidades
`python scripts/unificar_unidades.py datos.csv --conv "Distancia (millas):millas>km" --conv "Vel. max (mph):mph>kmh" --conv "Altura:pies_pulgadas>cm" --conv "Valor:texto_eur>eur" --conv "Precisión:frac>pct"`
Canónicas: metros, km (distancia recorrida), km/h, cm, kg, % en 0–100, € numéricos con fecha. Guarda la columna original (`__orig`) para auditar. Un valor en otra divisa se convierte con el tipo de cambio de la fecha del valor y se dice.

## 5. Coordenadas
`python scripts/unificar_coordenadas.py eventos.csv --proveedor opta|wyscout|statsbomb|metrica|centro_m|metros [--x2 … --y2 …] [--largo 105 --ancho 68] [--periodo periodo --invertir-periodo 2] --dibujo validacion.png`
Salida en metros, origen abajo a la izquierda, ataque de izquierda a derecha. Tabla de sistemas en `references/sistemas_coordenadas.md`.
- Los sistemas en % necesitan las medidas reales del campo para ser exactos; si no, 105 × 68 y se dice.
- Comprueba si el proveedor ya normaliza la dirección de ataque por equipo y parte; si no, `--invertir-periodo`.
- **Siempre mira el dibujo** antes de analizar (tiros en la portería que ataca, pases con sentido).

## 6. Otras trampas
Posiciones (CF, DC, ST → lista propia del club) · temporada («2025/26» frente a «2026») · minutos con o sin descuento · traspasos a mitad de temporada (una fila por equipo y otra total: elige una) · cortes de fecha distintos (no se mezclan) · nulo ≠ 0.

## 7. Salida
Carpeta `integracion/` con `fuentes.md`, `maestro.csv` actualizado, `cruce_<proveedor>/`, datos convertidos y dibujos de validación, más un resumen: cuántos jugadores cruzados por método, cuántos en revisión y qué decisiones quedan. Después, `datos-plataformas` para analizar y `powerbi-scouting` para el modelo en estrella (la dimensión jugador usa el ID propio).

## Práctica del curso
`references/laboratorio.md` con los datos ficticios de `assets/laboratorio/` (tres fuentes: agregado con nombres abreviados y unidades imperiales, eventos en yardas de StatsBomb, tracking en millas con dorsales y un error de nombre).
