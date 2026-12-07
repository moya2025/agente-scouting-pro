# Codificador de partidos · versión 1

Herramienta para codificar partidos en Windows sin tarjeta gráfica:

| Archivo | Para qué |
|---|---|
| `CODIFICADOR.html` | Página de codificación. Se abre con doble clic en Chrome o Edge, sin instalar nada |
| `EXPORTAR_CLIPS.cmd` / `.ps1` | Corta y rotula los clips, monta listas por fase y el videoinforme (necesita ffmpeg) |
| `exportar_clips.py` | Lo mismo en Python, para el itinerario técnico (Windows, Mac o Linux) |
| `ejemplo/partido_prueba.mp4` | Vídeo sintético de 4 minutos con reloj en pantalla, para probar sin partido real |
| `ejemplo/propuestas_ia_ejemplo.csv` | 8 «propuestas de la IA» para probar el modo revisión |

## Prueba en 10 minutos

1. **Abre `CODIFICADOR.html`** con doble clic (si se abre con otro programa: clic derecho → Abrir con → Chrome o Edge).
2. Rellena partido, competición y equipos arriba. En **⚙ Botonera y plantillas** pega los dorsales: `3 Salaverri` una línea por jugador.
3. **Carga el vídeo** `ejemplo/partido_prueba.mp4` (o arrástralo a la página).
4. Ve al segundo 5 y pulsa **Inicio 1.ª parte**. Ve al 2:00 y pulsa **Inicio 2.ª parte**. Desde ahí el minuto de juego sale bien.
5. Dale a reproducir (**Espacio**). Elige jugador, signo (**Z** + / **X** − / **C** =) y, si quieres, haz clic en el minicampo. Pulsa una tecla de la botonera (**1**–**9**, **A**, **S**…) cuando pase la acción.
6. **Importar CSV / propuestas IA** → `ejemplo/propuestas_ia_ejemplo.csv`. Aparece la barra **Modo revisión**:
   - **N** salta a la siguiente propuesta y reproduce su clip.
   - **Intro** acepta. Si antes cambias la etiqueta, el jugador o el corte, queda como *corregido*.
   - **Supr** rechaza.
   - El panel de métricas cuenta aceptadas, corregidas, rechazadas y añadidas a mano.
7. Filtra (por ejemplo, fase Defensa) y pulsa **▶ Ver filtrados seguidos**: reproduce solo esos clips, uno detrás de otro.
8. **Exportar eventos.csv**. Se descarga en tu carpeta de Descargas.
9. **Doble clic en `EXPORTAR_CLIPS.cmd`**, elige el CSV y el vídeo. Crea junto al CSV una carpeta `partido_prueba_clips` con:
   - `clips/` — un MP4 por acción con rótulo
   - `listas/` — una lista por fase con su cartela
   - `videoinforme.mp4` — portada más todas las listas
   - `indice_clips.csv`

Pásame el `eventos.csv` y te escribo el informe con esas observaciones.

## Instalar ffmpeg (una sola vez)

En PowerShell: `winget install Gyan.FFmpeg`, luego cierra y vuelve a abrir la ventana. Sin winget: descarga «release essentials» de gyan.dev, descomprime y renombra la carpeta a `ffmpeg` junto a este LEEME (debe quedar `ffmpeg\bin\ffmpeg.exe`).

Por línea de comandos, con opciones:

```
powershell -NoProfile -ExecutionPolicy Bypass -File .\EXPORTAR_CLIPS.ps1 -Csv .\eventos.csv -Video .\partido.mp4 -Agrupar etiqueta -Titulo "Salaverri vs CF Meseta"
```

`-Agrupar fase|etiqueta|jugador` · `-IncluirPendientes` (exporta también propuestas IA sin revisar) · `-Salida carpeta`.

## Teclas

| Tecla | Acción |
|---|---|
| Espacio | Play / pausa |
| ← → | ±3 s (con Mayús ±10 s) |
| ↑ ↓ | Velocidad |
| , . | Fotograma a fotograma |
| Q / W | Equipo local / visitante |
| Z / X / C | Signo + / − / = |
| I / O | Inicio / fin del clip del evento seleccionado en la posición actual |
| N / P | Siguiente / anterior propuesta pendiente |
| Intro / Supr | Aceptar / rechazar propuesta (Supr borra un evento manual; Ctrl+Z lo recupera) |
| Esc | Deseleccionar |

La botonera se edita en ⚙ con una línea por acción: `tecla;fase;ETIQUETA`. Sale de la ficha de requerimientos del club. **Guardar configuración** crea un `botonera_club.json` para reutilizarlo o pasárselo a los alumnos.

## Formato de `eventos.csv`

Separador `;`, UTF-8. Columnas: `id;partido;fecha;competicion;minuto_juego;tc_inicio;tc_fin;jugador;dorsal;fase;etiqueta;signo;zona;contexto;descripcion;confianza;origen;equipo;tc_evento;estado;x;y;etiqueta_ia`

- `tc_*` en segundos del vídeo.
- `zona` = tercio (`def`/`med`/`ata`) más carril (`izq`/`cen`/`der`), visto desde el equipo que ataca.
- `origen` = `marca_usuario` o `ia`.
- `estado` = `manual`, `pendiente`, `aceptado`, `corregido` o `rechazado`.
- `etiqueta_ia` guarda lo que propuso la IA, para medir sus aciertos.

Un pre-análisis automático solo tiene que generar este CSV con `origen=ia` para entrar en el modo revisión.

## Límites de esta versión

- Los eventos se guardan en el navegador donde codificas. Exporta el CSV al terminar: es tu copia. Para seguir otro día, vuelve a abrir la página y carga el mismo vídeo.
- Reproduce lo que reproduce el navegador: MP4 con H.264 va siempre; algunos MKV o vídeos de cámara no. Si no se ve, conviértelo antes: `ffmpeg -i entrada.mkv -c:v libx264 -preset veryfast -crf 23 -c:a aac salida.mp4`.
- El videoinforme sale sin sonido.
- Sin pre-análisis automático todavía (fase 2, en Python).
