---
name: analisis-equipo
description: >
  Análisis de cualquier equipo, el propio o uno ajeno, sin que haya un fichaje de por medio: modelo de juego por fases,
  sistemas usados, rendimiento frente a su liga, puntos fuertes y débiles con evidencia, tramos de los goles, local y
  visitante, y plan de mejora. Esta skill debe usarse cuando el usuario pide «analiza a mi equipo», «qué le pasa al
  Getafe», «por qué encajamos tanto», «puntos débiles del Betis», «cómo juega el líder», «compara a estos dos equipos»,
  «informe trimestral de rendimiento», o quiere detectar deficiencias colectivas de un equipo o de una línea.
metadata:
  version: "0.8.0"
---

# Análisis de equipo

Aplica `reglas-scouting`, el vocabulario de `conocimiento-juego` y la ficha del club si el equipo es el propio. Para
preparar un partido contra él, usa `analisis-rival`; esta skill describe y diagnostica.

## 1. Datos (sin red: de la base local)
- Si la base no tiene la liga y la temporada, mira `conectores-fuentes` (`base_ligas.py consultar cobertura`). Si faltan
  datos, **pregunta antes de conectar** (el agente trabaja sin conexión por defecto).
- Perfil frente a la liga:
  `python scripts/perfil_equipo.py --equipo "Nombre" --liga ES1 --temporada 2026-27 [--ultimos 10] --salida perfil.md`.
  Por partido, a favor y en contra, lleva goles, tiros, tiros a puerta, xG si el proveedor lo da, posesión, córners,
  faltas y tarjetas. Añade el puesto en la liga, los goles por tramos de 15 minutos, los sistemas de partida y la
  comparación entre local y visitante. Marca las **señales** (cuartil peor) y las **fortalezas** (cuartil mejor).
  Por debajo del mínimo (`analisis_equipo.min_partidos`, 5) no marca nada.
- Clasificación y forma: `base_ligas.py consultar clasificacion --liga ES1`. Jugadores con más minutos:
  `consultar jugadores --liga ES1`.
- Exportaciones manuales que haya pasado el usuario (FBref, otras plataformas): `consultar manual` y `datos-plataformas`.
- Nivel del rival y de la liga: Elo (`consultar elo`) y `contexto-observacion`.

## 2. Diagnóstico
1. **Cómo juega:** sistemas con y sin balón, por fases (inicio, creación, finalización; bloques; transiciones; ABP),
   con la plantilla de `conocimiento-juego/references/principios_y_fases.md`.
2. **Señales del dato → hipótesis.** Cada señal del perfil se convierte en una hipótesis con el catálogo
   (`conocimiento-juego/references/catalogo_deficiencias.md`): síntoma, causas posibles y lo que la confirmaría.
3. **Confirmar en vídeo.** Toda deficiencia que se afirme lleva clips con minuto (`videoanalisis-scouting`). Si no hay
   vídeo, se queda como hipótesis y se dice.
4. **Contexto:** nivel de los rivales, local o visitante, bajas, cambio de entrenador y momento de la temporada. Un
   equipo con los peores números contra los cinco primeros puede ser normal contra el resto.
5. **Por líneas y por jugador:** cuando una señal apunta a una línea (por ejemplo, centros desde un carril), cruza con
   `jugadores_partido` y `analisis-individual` para separar lo individual de lo colectivo.

## 3. Salida
- **Conclusión en una frase**, después 3 fortalezas y 3 deficiencias como máximo, cada una con su evidencia y su límite.
- **Plan de mejora:** por deficiencia, la corrección (tarea, ajuste de rol o de estructura) y el dato que debe moverse
  para saber si funciona, en cuántos partidos.
- Para el cuerpo técnico, tablas y clips; para jugadores, visual y sin siglas; para la dirección, comparación con la
  liga y tendencia. Si se entrega como informe, pasa por `evaluar-informe`.
