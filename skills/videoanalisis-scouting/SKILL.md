---
name: videoanalisis-scouting
description: >
  Analiza vídeos de partidos o clips: codificación por teclas con el codificador incluido, revisión de propuestas
  automáticas, etiquetado con el código de scouting, corte y rotulado de clips, fotogramas anotados y videoinformes.
  Esta skill debe usarse siempre que el usuario pase un vídeo o un eventos.csv, o diga «codificar el partido»,
  «taguear», «marcar acciones», «cortar clips», «videoinforme», «dame el codificador» o «revisar las propuestas de la IA».
metadata:
  version: "0.2.0"
---


# Videoanálisis y videoinforme de scouting

Aplica `reglas-scouting`. Lee la ficha del club con `ficha-club`: su botonera y sus definiciones observables mandan sobre las etiquetas genéricas de la sección 3. Sus salidas alimentan `informe-scouting-jugador` y `departamento-scouting`.

## Kit de codificación (en esta skill, `assets/codificador/`)
- `CODIFICADOR.html`: página offline (Chrome/Edge) para codificar con teclas, minicampo, minuto de juego, línea de tiempo, filtros, playlist y **modo revisión** de propuestas IA (Intro acepta, Supr rechaza, cambios = corregido) con métricas de aciertos.
- `EXPORTAR_CLIPS.cmd` / `.ps1` (Windows, doble clic) y `exportar_clips.py` (cualquier sistema): cortan y rotulan clips, listas por fase/etiqueta/jugador y `videoinforme.mp4`. Requieren ffmpeg.
- `LEEME.md` (prueba en 10 minutos) y `ejemplo/` (vídeo sintético y propuestas IA de ejemplo).

**Agente de vídeo (lo que el usuario puede pedir):**
- «Marca las transiciones / pases entre líneas / pérdidas / ABP de este partido»: genera un instrumento con esas categorías (`observacion-sistematica`), haz la primera pasada y entrega `propuestas_ia.csv` para revisar en el codificador.
- «Quiero marcar yo lo que vea»: entrega el codificador; con la tecla **M** (marca libre) el usuario escribe cualquier etiqueta en el minuto que quiera («PASE ENTRE LÍNEAS | Creación»). Las marcas libres entran en el CSV como cualquier evento.
- «Analiza lo que marqué»: lee `eventos.csv`, resume por fase, etiqueta, signo, contexto y tramo de 15', y propone clips para el videoinforme.

Cuando el usuario quiera codificar él mismo («dame el codificador», «quiero marcar yo el partido»):
1. Genera la botonera desde la ficha del club (bloque «Botonera») y guárdala como `botonera_club.json` con este formato: `{"botones":"<líneas tecla;fase;ETIQUETA>","pl":"<dorsal nombre por línea>","pv":"","pre":5,"post":5}`.
2. Entrega en un solo ZIP el kit + `botonera_club.json` (el usuario la carga en ⚙ → Cargar configuración).
3. Cuando devuelva `eventos.csv`, sigue con la sección 4 (resumen) y la 5 (clips) o pásalo al informe.

Cuando el agente haga una primera pasada (modo B de la sección 2) sobre un vídeo largo: escribe las propuestas como `propuestas_ia.csv` con el esquema de la sección 4, `origen=ia`, `confianza` y `estado` vacío, para que el usuario las revise en el modo revisión. Así el agente propone y el analista decide.

## 0. Qué se puede y qué no (dilo con franqueza al empezar si el encargo lo exige)
- Veo fotogramas, no el vídeo en continuo. Analizo bien clips cortos y momentos marcados; en un partido completo trabajo por muestreo de fotogramas.
- Identificar a un jugador exige verle el dorsal o la equipación en imagen; si es ambiguo, lo marco con confianza baja y pido confirmación.
- No hay seguimiento automático fiable de 22 jugadores ni métricas físicas (distancia, velocidad) desde vídeo de TV.
- El modo más fiable: Mariano da minutos aproximados o una lista de acciones y yo localizo, verifico, etiqueto, corto y monto. El barrido automático sirve para encontrar candidatos de acción, no para contarlo todo.
- Solo vídeos que entregue el usuario (archivo). No descargar de plataformas de streaming ni sortear protecciones.

## 1. Preparación
- Copia el vídeo a una carpeta de trabajo (los adjuntos son de solo lectura). `ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of json video.mp4`.
- Pide (si no lo dio): jugador(es) objetivo, dorsal, color de equipación, partido (equipos, fecha, competición) y si el marcador/reloj aparece en pantalla.

## 2. Localizar acciones
- **Modo A, marcas del usuario:** convierte cada marca («43:12 temporiza 1x1») en una ventana [t-6 s, t+6 s]; extrae 3–4 fps de la ventana (`ffmpeg -ss T0 -i v.mp4 -t 12 -vf fps=3,scale=960:-1 w_%03d.jpg`) y compón una hoja de contacto (`-vf fps=3,scale=480:-1,tile=4x3`) para verla de una vez.
- **Modo B, barrido:** hojas de contacto de 1 fotograma cada 2–5 s por bloques de 5 min (`fps=1/3,scale=320:-1,tile=6x5`); localiza situaciones del jugador (balón cerca, duelos, ABP) y vuelve sobre ellas en Modo A. Lee el reloj del marcador en pantalla para fijar el minuto de juego; si no hay, usa el tiempo del vídeo.
- Coste: un partido completo son muchas hojas; avisa y propón empezar por una parte o por fases concretas.

## 3. Código de etiquetas (base; la botonera de la ficha del club manda)
Cada acción: fase + comportamiento + signo (+/−).
- Inicio/construcción: SALIDA CORTA, CONSTRUCCIÓN LARGA, CONDUCE PARA FIJAR, LÍNEA DE PASE Y PERFIL CORPORAL, HOMBRE LIBRE, TERCER HOMBRE, SALIDA HACIA PIE NO HÁBIL, PÉRDIDA EN SALIDA.
- Creación/finalización: RECEPCIÓN ENTRELÍNEAS, GIRO ORIENTADO, PASE QUE SUPERA LÍNEA, TALENTO PARA ATACAR, CENTRO (BUENO / IRREGULAR), LLEGADA AL ÁREA, REMATE, DESMARQUE DE RUPTURA.
- Defensa: BUENAS TEMPORIZACIONES 1X1, NO TEMPORIZA – SUPERADO, BUENOS / MALOS PERFILES DEFENSIVOS, BUENOS CIERRES, MALA PROTECCIÓN DE PASILLOS INTERIORES, BUENA / MALA DEFENSA DE ÁREA, MALA GESTIÓN DE INFERIORIDAD, AGRESIVO MARCANDO DE ESPALDAS, BUENOS / MALOS DESPEJES, DEFENSA DE ESPALDA.
- Duelos y físico: DUELO AÉREO GANADO / PERDIDO, JUEGO AÉREO EN CARRERA, NO DOMINA JUEGO AÉREO, ÁGIL – GIROS RÁPIDOS, LENTOS GIROS, REPLIEGUE, PRESIÓN TRAS PÉRDIDA.
- Disciplina: FALTA TÁCTICA, FALTA REACTIVA (LLEGA TARDE), TARJETA, PENALTI COMETIDO.
- ABP: ATAQUE / DEFENSA en córner y falta lateral (zona, marca, rechace).

## 4. Registro de eventos (`eventos.csv`)
Columnas: id, partido, fecha, competicion, minuto_juego, tc_inicio, tc_fin, jugador, dorsal, fase, etiqueta, signo, zona (tercio def/med/ata × carril izq/cen/der), contexto (marcador, local/visitante, nivel rival), descripcion, confianza (alta/media/baja), origen (marca_usuario / ia), equipo, tc_evento, estado (manual / pendiente / aceptado / corregido / rechazado), x, y, etiqueta_ia. Separador `;`, tiempos en segundos del vídeo. Es el formato que exporta el codificador. Resumen por fase y etiqueta con conteos + / − y ratio; nunca extrapoles a «por 90» desde un muestreo incompleto.

## 5. Clips rotulados y videoinforme
- Con un `eventos.csv` del codificador, usa directamente `python assets/codificador/exportar_clips.py --csv eventos.csv --video partido.mp4 [--agrupar fase|etiqueta|jugador] [--titulo "..."]`: aplica estos mismos filtros de ffmpeg y solo exporta eventos validados.
- Corte preciso: `ffmpeg -ss T0 -i v.mp4 -t D -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -an clip_NN.mp4` (añade `-c:a aac` si hay audio útil).
- Rótulo inferior del estilo de los informes: `drawbox=x=0:y=ih-90:w=iw:h=90:color=0x111b2e@0.85:t=fill` + `drawtext` (fuente Inter Bold, `fc-match -f '%{file}' 'Inter:bold'`) con la etiqueta en oro 0xd8b46b y «Jugador · minuto · marcador» en blanco a la derecha. Escapa los dos puntos del texto (`43\:12`).
- Cartela de fase: `color=c=0x111b2e:s=1280x720:d=2:r=25` + drawtext centrado («SIN BALÓN», «CONSTRUCCIÓN»…).
- Montaje: mismas resolución, fps y pix_fmt en todas las piezas; concat demuxer con `-c copy` o, si difieren, filtro `concat`. Orden: portada (nombre, partido), fases, cierre con veredicto.
- Tipos de videoinforme: individual de candidato, individual rival, colectivo rival por fases, colectivo propio post-partido, comparativa de candidatos.
- Usa `-preset veryfast` salvo que pidan máxima calidad.

## 6. Fotogramas anotados
Extrae el fotograma clave (`-ss T -frames:v 1`) y anótalo con PIL: círculo dorado al jugador, flechas de movimiento/pase, líneas de pase o de la línea defensiva, zonas sombreadas, etiqueta en caja navy. Estos PNG van a la página «Lectura de vídeo» del informe.

## 7. Medir a la IA
Si el CSV trae propuestas revisadas, informa: aceptadas, corregidas (y de qué etiqueta a cuál, con `etiqueta_ia`), rechazadas, añadidas a mano. Precisión = (aceptadas + corregidas) / revisadas. Las añadidas a mano son lo que la IA no vio. No extrapoles a «por 90» si el partido no se codificó entero.

## 8. Control de calidad y entrega
- Comprueba con ffprobe la duración de cada clip y del montaje; mira 2–3 fotogramas del vídeo final para confirmar que el rótulo se lee.
- Entrega: `videoinforme_<jugador>.mp4`, `eventos.csv`, carpeta de fotogramas anotados y un resumen en el chat (tabla por fase con + / −, 3 conclusiones, qué no se pudo ver). Separa lo visto en imagen de lo inferido.