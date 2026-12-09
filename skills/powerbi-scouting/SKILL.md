---
name: powerbi-scouting
description: >
  Cuadros de mando de scouting en Power BI a partir de exportaciones normalizadas, eventos de vídeo y seguimiento:
  modelo en estrella, medidas DAX y páginas tipo. Esta skill debe usarse cuando el usuario pide «cuadro de mando»,
  «Power BI», «dashboard de delanteros», «visualiza la base de datos», «modelo de datos para Power BI», o quiere
  repetir un informe tipo «Delanteros 2 RFEF G4».
metadata:
  version: "0.3.0"
---

# Power BI de scouting

Aplica `reglas-scouting`. Power BI Desktop es gratuito (Windows). Si la sesión ofrece un artefacto de cuadro de mando, puedes construir allí una versión equivalente para compartir.

## Procedimiento
1. Normaliza cada exportación con `datos-plataformas` (`normalizar_exportacion.py`).
2. Modelo: `python scripts/modelo_powerbi.py --datos a_normalizado.csv [b…] --salida modelo_pbi [--eventos eventos.csv] [--seguimiento seguimiento.csv]` → dimensiones (jugador, equipo, competición) + hechos (rendimiento, eventos, seguimiento) + `LEEME_POWERBI.md` con relaciones y medidas DAX (p90, percentil, media del grupo, balance de acciones, última valoración).
3. En Power BI Desktop: Obtener datos → Texto/CSV (o Libro de Excel → Navegador → Cargar / Transformar en Power Query) → relaciones como indica el LEEME.
4. Páginas tipo: Buscador (segmentadores + tabla), Cuadrantes (dispersión + líneas de media), Jugador (tarjetas + evolución), Vídeo (fase × etiqueta).
5. Filtros: de objeto visual, de página (p. ej. minutos ≥ 900) y de todas las páginas. Rotula fuente y corte en cada página.

## Salida
Carpeta del modelo + guía paso a paso adaptada a la pregunta del usuario (qué visual, qué campos, qué filtro).
