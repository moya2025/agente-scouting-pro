---
name: analisis-rival
description: >
  Análisis del rival para preparar un partido: modelo de juego, fases, ABP, goles a favor y en contra, jugadores
  influyentes y plan. Esta skill debe usarse cuando el usuario pide «informe del rival», «cómo juega el próximo
  rival», «análisis del Real X», «goles del rival por carril», «ABP del rival», «videoinforme del rival», o pasa
  vídeo, datos o informes de partido (p. ej. PDF de Wyscout) de un equipo contrario.
metadata:
  version: "0.7.0"
---

# Análisis del rival

Aplica `reglas-scouting`. El destinatario es el cuerpo técnico: concreto, accionable, con imágenes.

## 1. Material
- Últimos 3–5 partidos del rival (vídeo propio o de plataforma), alineaciones por jornada, informes de partido de la plataforma (formaciones con % de tiempo, recuperaciones y pérdidas por zonas, tiros con xG, PPDA) y estadísticas exportadas.
- Contexto: clasificación, racha, bajas, entrenador y cambios recientes (`contexto-observacion`).
- Si hay informe **prepartido** de plataforma: once y formación más habituales (con % de uso), comparativas por fase, recuperaciones y pérdidas por zonas (12 cuadrantes), finalización, mejores jugadores por métrica. Del **postpartido**: posiciones medias (compacto y estrecho = difícil de atacar por dentro), formaciones por franjas de minutos, dinámica de xG, intensidad de presión a lo largo del partido, ataques por banda.
- Estadísticas del rival filtradas por casa/fuera y por marcador (cómo se comporta ganando o perdiendo) y goles por tramos de 15 minutos.

## 2. Codificar
- Con el codificador (`videoanalisis-scouting`), instrumento de rival: inicio (corto/largo), creación, finalización, pérdida→transición defensiva, recuperación→transición ofensiva, bloque defensivo (alto/medio/bajo), presión tras pérdida, ABP a favor y en contra (lanzador, zona, rematador).
- Goles a favor y en contra en la hoja **Registro de goles** (`excel-scouting`): carril (izquierdo, central, derecho) × tipo (combinatorio, directo, contraataque, estrategia). La hoja «Goles rival» calcula la matriz.

## 3. Analizar
- **Orden del informe (diez cajas):** contexto (meteorología, terreno, árbitro, bajas, forma de los últimos 5 partidos propios y del rival) → once más probable con dudas puesto a puesto y variantes → DAFO del rival (sus debilidades = nuestras oportunidades) → jugadores clave (alto potencial, contextuales —el equipo juega distinto sin ellos—, bajo potencial —dónde hacer daño—) con pie dominante → ataque por fases 1-2-3 → transición ataque-defensa → defensa por bloque alto/medio/bajo → transición defensa-ataque → goles a favor y en contra por zona del área y tipo → ABP por tipo (córner por lado, faltas frontales/laterales cercanas/lejanas, saques de banda, penaltis con lado y altura por lanzador).
- **Valor añadido obligatorio:** cada patrón del rival lleva debajo «qué hacemos nosotros», en el lenguaje del modelo de juego de la ficha. Un informe que solo describe no está terminado.
- **Espacios de fase** al describir presión y defensa: intervención (cerca del balón), ayuda mutua, cooperación (lado débil, carreras a la espalda).
- **Del patrón a la tarea:** si la matriz de goles concentra varios goles en un mismo carril y tipo, nómbralo y propón el contexto de entrenamiento que lo trabaja.
- Modelo por fases y comportamientos por bloque; estructura ofensiva y defensiva con imágenes anotadas.
- Patrones: por dónde ataca y por dónde le hacen daño (matriz de goles), intensidad de presión (PPDA si hay dato), zonas de recuperación y pérdida.
- Jugadores influyentes y decisivos: rol, perfil, pie, fortalezas y cómo neutralizarlos.
- ABP: ofensiva (lanzadores, movimientos, rematadores) y defensiva (zonal/individual/mixta, rechaces).
- **Portero rival**: PSxG recibido, centros recibidos en el área frente a centros detenidos, % de pases largos. Un portero que detiene pocos centros con volumen alto → atacar con centros.
- Lectura de zonas: dónde recupera más el rival → atacar por otro lado; dónde pierde más → presionar ahí.
- Si el club tiene cantera, pide al entrenador los rivales destacados del partido: alimentan a la vez el informe y la base de datos de scouting.

## 4. Salida
- **Visual, corto y práctico:** píldoras de vídeo de 2–3 min, sesión total de 10–20 min; 2 campogramas y unas 6 métricas, no más. Siglas traducidas para jugadores («no presiona arriba», no «PPDA alto»).
- **Calendario:** el rival se prepara con 1–2 semanas de antelación; con partido entre semana, versión reducida (contexto, once, 3 claves, ABP).
- Informe estructura **E4** (`informe-scouting-jugador/references/PROMPT_HTML_INFORMES.md`) o resumen de 2 páginas.
- Videoinforme rival por fases con `EXPORTAR_CLIPS` (agrupar por fase).
- Cierre: 3–5 claves para el plan de partido (qué explotar, qué neutralizar) y 3 preguntas para el entrenador.
- Pasa por `evaluar-informe` (estructura E4).
