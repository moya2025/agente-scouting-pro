# Sistemas de coordenadas por proveedor

| Proveedor | Escala | Origen | Eje Y | Dirección de ataque | `--proveedor` |
|---|---|---|---|---|---|
| Opta / Stats Perform | 0–100 × 0–100 (% del campo) | abajo a la izquierda | hacia arriba | normalizada por equipo (cada equipo ataca hacia x = 100) | `opta` |
| Wyscout | 0–100 × 0–100 (%) | arriba a la izquierda | hacia abajo | normalizada por equipo | `wyscout` |
| StatsBomb | 120 × 80 yardas | arriba a la izquierda | hacia abajo | normalizada por equipo | `statsbomb` |
| Metrica Sports (datos de muestra) | 0–1 × 0–1 | arriba a la izquierda | hacia abajo | **no** normalizada: cambia en la 2.ª parte | `metrica` + `--invertir-periodo 2` |
| Tracking tipo SkillCorner / Second Spectrum | metros | centro del campo | hacia arriba | depende del proveedor | `centro_m` |
| Propio en metros | metros | abajo a la izquierda | hacia arriba | — | `metros` |

Comprueba siempre la documentación de la versión concreta que te entregan: los proveedores cambian convenciones entre productos y versiones. El dibujo de validación es la prueba final.

## Conversión a metros
- % → metros: `x_m = x / 100 × largo`, `y_m = y / 100 × ancho` (e invertir Y si el origen está arriba: `y_m = ancho − y_m`).
- Yardas de StatsBomb → metros: `x_m = x / 120 × largo`, `y_m = ancho − y / 80 × ancho`. Se reescala al campo de referencia, no se multiplica por 0,9144: las 120 × 80 yardas son una escala fija, no la medida real del campo.
- Centro → esquina: `x_m = x + largo / 2`, `y_m = y + ancho / 2`.
- Campo de referencia: 105 × 68 m (medidas recomendadas por la FIFA para estadios de partidos internacionales). Con las medidas reales del estadio, la conversión de % es exacta.

## Dirección de ataque
Si el proveedor no normaliza, en una parte el equipo ataca hacia la derecha y en la otra hacia la izquierda. Se gira 180° (x → largo − x, y → ancho − y) en las filas de la parte que ataca al revés. Con dos equipos, cada uno se normaliza por separado.

## Librerías que lo hacen por ti
- `kloppy`: carga StatsBomb, Opta, Wyscout, Metrica, SkillCorner… a un modelo común y transforma coordenadas.
- `mplsoccer`: `Standardizer` para pasar de un proveedor a otro y dibujar campos.
El script del agente es deliberadamente simple para que se entienda la transformación; en producción, usa una de estas librerías.
