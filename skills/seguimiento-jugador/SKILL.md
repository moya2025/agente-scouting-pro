---
name: seguimiento-jugador
description: >
  Seguimiento de jugadores durante meses: expediente vivo por jugador con observaciones fechadas, datos por corte,
  tendencia, alertas y feedback periódico. Esta skill debe usarse cuando el usuario dice «sigue a X», «añade X al
  seguimiento», «actualiza el seguimiento», «cómo va X este mes», «qué ha cambiado en mis jugadores seguidos»,
  «dame el parte mensual», o quiere programar una revisión periódica de su lista.
metadata:
  version: "0.4.0"
---

# Seguimiento de jugadores

Aplica `reglas-scouting`. Cada jugador seguido tiene un **expediente** que crece con el tiempo; el agente lo lee antes de opinar y lo actualiza después.

## Dónde vive
`scouting/seguimiento/<apellido-nombre>.md` en el proyecto (si hay Projects) o en la carpeta de trabajo, más una tabla índice `scouting/seguimiento/INDICE.md`. Formato en `references/formato_expediente.md`. En Excel, hoja «Seguimiento» de `excel-scouting`.

## Alta
1. Investigación inicial (`investigacion-jugador`) y, si hay, análisis (`analisis-individual`).
2. Crea el expediente: estado (SEGUIR / PRIORITARIO / DESCARTADO / FICHADO), prioridad, puesto objetivo, veredicto actual, criterios de cambio (los «qué cambiaría el veredicto»), próximos partidos a ver.

## Actualización (cada vez que el usuario lo pide o en la revisión programada)
1. Lee el expediente y la fecha de la última entrada.
2. Busca lo nuevo desde esa fecha: partidos y minutos, goles y acciones, lesiones públicas, cambios de rol o de entrenador, contrato y mercado, noticias. Añade lo que el usuario observó o codificó.
3. Escribe una entrada fechada: fuente · qué consta · lectura · valoración del periodo (si hay evidencia). Incluye también **notas de gestión** fechadas aunque no sean de juego (p. ej. «el representante dice que no renueva»): a los meses son lo que más vale.
4. Calcula la **tendencia** (sube / estable / baja) con las últimas 3 entradas y comprueba los **criterios de cambio**: si se cumple uno, propón cambiar el veredicto (no lo cambies solo).
5. **Alertas**: lesión, pérdida de titularidad, fin de contrato < 12 meses, interés de otros clubes publicado, rendimiento fuera de rango, cambio de entrenador, salto de categoría o debut.

## Feedback periódico
- **Parte mensual**: tabla de la lista (jugador · estado · tendencia · minutos del mes · alerta · siguiente paso) + 3 líneas de lo más relevante.
- Si la sesión permite tareas programadas, ofrece una revisión mensual automática que ejecute esta skill sobre el índice y deje el parte en el proyecto.

## Salida
Expediente actualizado, índice actualizado y, si se pide, parte mensual o gráfico de evolución (valoraciones por fecha).
