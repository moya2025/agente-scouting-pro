---
name: ficha-club
description: >
  Memoria del agente: la ficha de requerimientos del club (identidad, modelo de juego, perfiles por posición,
  escala de valoración, físico, condiciones de la búsqueda, normativa, adaptación, personalidad). Esta skill debe
  usarse cuando el usuario dice «configura mi club», «crea la ficha del club», «este es nuestro modelo de juego»,
  «el perfil del lateral que buscamos», «actualiza la ficha», o cuando otra skill necesita saber qué busca el club
  antes de evaluar a un jugador, armar un listado, un once ideal, un DAFO o la botonera del codificador.
metadata:
  version: "0.1.0"
---

# Ficha de requerimientos del club (memoria del agente)

Aplica `reglas-scouting`. La ficha es la única pieza que cambia de un club a otro. Todas las skills la leen. Un agente con buena ficha produce informes con criterio; sin ficha, solo produce informes genéricos.

## Dónde vive
Busca en este orden y usa la primera que exista:
1. Documento del proyecto `scouting/club/FICHA_CLUB.md` (si hay herramienta de Projects).
2. Archivo `FICHA_CLUB.md` en la carpeta de trabajo del usuario.
3. Si no existe ninguna: avisa en una línea y ofrece crearla. Mientras tanto, evalúa con criterio genérico y escribe en el informe «sin ficha de club: valoración genérica».

Guarda siempre en el mismo sitio donde la encontraste. Una sola ficha por club; si el usuario trabaja con varios clubes, `FICHA_CLUB_<club>.md`.

## Crear la ficha
1. Usa la plantilla `references/plantilla_ficha_club.md` (9 bloques). El ejemplo `references/ejemplo_club_ficticio.md` muestra el nivel de detalle esperado.
2. Pregunta por bloques, no todo de golpe: primero bloques 1–3 (identidad, modelo de juego, perfiles), luego 4–6, por último 7–9. Acepta documentos, capturas o notas que el usuario pegue y extrae de ahí.
3. En los perfiles por posición, cada rasgo lleva: tipo (imprescindible, deseable o descartante) y **cómo se observa en vídeo** («temporiza: no salta al primer amago, orienta hacia fuera»). Sin esa definición observable, el rasgo no sirve para etiquetar clips.
4. Genera además la **botonera del codificador**: una línea `tecla;fase;ETIQUETA` por comportamiento observable de los perfiles prioritarios (máximo 18, teclas 1–9, 0 y A S D F G H K L). Guárdala en la ficha, en el bloque «Botonera».
5. Muestra un resumen de 5–8 líneas y guarda.

## Usar la ficha
- Al evaluar a un jugador: compara con el perfil de su puesto. Cada imprescindible queda como cumple / no cumple / sin evidencia; cada descartante como presente / ausente / sin evidencia.
- En listados y rankings: filtra con el bloque 6 (edad, coste, operación, mercados) y el 7 (normativa).
- En videoanálisis: la botonera y las definiciones observables mandan sobre las etiquetas genéricas.
- Bloques 8 y 9 (adaptación, personalidad) son opcionales y nunca descartan por religión, origen ni salud (ver `reglas-scouting`).

## Actualizar
- Cambios del usuario: edita solo el bloque afectado y añade una línea al historial al final de la ficha (fecha, qué cambió).
- Aprendizajes promovidos por `aprendizaje-scout` que afectan al club entran aquí, con la fecha.
- No borres información sin que el usuario lo pida.
