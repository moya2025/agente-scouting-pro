# Laboratorio · Unir tres fuentes en un modelo homogéneo

Datos ficticios en `assets/laboratorio/` (jugadores y clubes inventados). Duración: 60–90 minutos. Requisitos: Python 3.10+, pandas, matplotlib.

## Material
| Archivo | Simula | Trampas |
|---|---|---|
| `maestro.csv` | Tabla maestra del club (8 jugadores, ID propio, alias, dorsal) | Dos jugadores casi homónimos: Daniel **Rubio** Sanz y Daniel **Ruiz** Sánchez, en el mismo equipo |
| `fuente_a_agregado.csv` | Export agregado de una plataforma | Nombres abreviados («M. Salaverri», «D. Rubio»), apodo («Oski»), alias de equipo («Atlantico», «R. Montaña»), altura en pies, valor como texto («1,5 M €», «€2.5m», «1.200.000»), precisión en 0–1, un jugador que no está en el maestro |
| `fuente_b_eventos.csv` | Eventos con coordenadas StatsBomb (120 × 80 yardas) | Simula un proveedor que **no** normaliza la dirección: en la 2.ª parte ataca hacia la izquierda |
| `fuente_c_tracking.csv` | Resumen físico de tracking | Distancia en millas, velocidad en mph, equipo abreviado («Atl.»), dorsales y un **error del proveedor**: el dorsal 4 aparece como «D. Ruiz» |
| `equipos_alias.csv` | Alias de equipos | — |

## Pasos
1. **Inventario** (10 min): rellena `fuentes.md` con granularidad, unidades, coordenadas y clave de jugador de cada archivo. ¿Qué preguntas puede responder cada uno y cuáles no?
2. **Cruce A** (15 min):
   `python ../../scripts/cruzar_jugadores.py --maestro maestro.csv --fuente fuente_a_agregado.csv --proveedor wyscout --nombre Jugador --equipo Equipo --temporada Temporada --nacimiento Nacimiento --alias-equipos equipos_alias.csv --unico --salida cruce_a`
   Esperado: 7 automáticos (2 por nacimiento + equipo, 5 por nombre + equipo, incluido el apodo «Oski»). Pablo Ferrer queda como **nuevo**: ¿lo das de alta en el maestro?
3. **Cruce B con ID** (10 min): añade `--id id_statsbomb --actualizar-maestro`. Vuelve a ejecutarlo: ahora todos entran por `id_proveedor`. Comenta por qué esto ahorra trabajo cada semana.
4. **Cruce C con dorsal** (15 min): `--dorsal Dorsal --unico`. Esperado: 2 filas en revisión (el mismo ID asignado dos veces), con la pista «el dorsal 4 es de J004 Daniel Rubio Sanz». Escribe la decisión en `decisiones.csv`, por ejemplo `tracking,d ruiz|montana||4,J004`, y vuelve a ejecutarlo con `--decisiones decisiones.csv`. ¿Por qué el dorsal no puede ser el ID?
5. **Unidades** (10 min):
   `python ../../scripts/unificar_unidades.py fuente_c_tracking.csv --conv "Distancia (millas):millas>km" --conv "Vel. max (mph):mph>kmh"` y
   `python ../../scripts/unificar_unidades.py fuente_a_agregado.csv --conv "Altura:pies_pulgadas>cm" --conv "Valor de mercado:texto_eur>eur" --conv "Precisión pases:frac>pct"`.
   Comprueba: 6,4 millas ≈ 10,3 km; 6'1" ≈ 185,4 cm; «€2.5m» = 2.500.000 €.
6. **Coordenadas** (15 min):
   `python ../../scripts/unificar_coordenadas.py fuente_b_eventos.csv --proveedor statsbomb --x2 end_x --y2 end_y --dibujo sin_girar.png`, y otra vez con `--periodo periodo --invertir-periodo 2 --dibujo girado.png`. Compara los dibujos: en el primero hay tiros hacia la portería propia.
7. **Unir** (10 min): con `fuente_con_id.csv` de cada cruce, une agregado + físico + eventos por `id_propio` en una tabla y calcula un indicador sencillo (p. ej. tiros por 90 frente a distancia por 90). Declara la población y el corte.

## Preguntas para el debate
- ¿Qué afirmación sobre un jugador permite el tracking y no el agregado?
- Si la IA te dice que Asante «presiona mucho» con solo la fuente A, ¿de dónde puede salir eso?
- ¿Qué pasaría con un ranking por 90 si no filtras a Pablo Ferrer (90 minutos)?

## Solución de referencia
Las salidas esperadas se comprueban con la prueba R8 de `evals-agente` (`regresion.py`).
