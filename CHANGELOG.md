# Cambios

## 0.4.0 · 2026-12-09 · lo aprendido en las partes 2 y 3 del curso (con audio)
- 13 skills afinadas con los criterios dichos en clase: reglas-scouting (fiabilidad del dato de proveedor; el dato
  filtra y contrasta, no decide), datos-plataformas (trampas de exportación por plataforma, REAP y métricas propias,
  porteros), contexto-observacion (lista de contextos a cubrir), fase-cantidad (embudo trazable, búsquedas vivas como
  alertas, listas frente a búsquedas, rivales propuestos por entrenadores), fase-calidad (un informe por partido,
  playlist del jugador), seguimiento-jugador (notas de gestión fechadas, más alertas), excel-scouting (perfil,
  comodín, clip, estados de conclusión, goles piramidales), observacion-sistematica (códigos, registrar al terminar la
  acción, compartir el instrumento), talento-cantera (definición de talento, entorno, psicología, juego de calle,
  talent transfer), departamento-scouting (auditoría anual del proceso, supervisión semanal, DAFO del departamento,
  roles), analisis-rival (pre y postpartido, zonas, portero rival), powerbi-scouting (N superior, segmentación,
  líneas de promedio, Radar Chart), ingesta-clases (problemas de Windows al transcribir).
- normalizar_exportacion.py: aparta filas «Promedio»/totales en `*_resumen.csv` y calcula `efectividad_tiro` y
  `goles_menos_xg`.
- excel_scouting.py: columnas Comodín y Clip, conclusiones SEGUIR OBSERVANDO / OBSERVAR, hoja Supervisión con fórmulas.
- transcribir.py: si Windows bloquea PyAV, decodifica con ffmpeg (imageio-ffmpeg).
- Regresión R7 (export de equipo y supervisión).

## 0.3.0 · 2026-12-09 · skills del curso (módulos 2 y 3)
- 15 skills nuevas: fase-cantidad, fase-calidad, once-ideal, analisis-rival, analisis-individual, perfil-persona,
  investigacion-jugador, contexto-observacion, seguimiento-jugador, talento-cantera, datos-plataformas, excel-scouting,
  powerbi-scouting, observacion-sistematica, ingesta-clases.
- Scripts: normalizar exportaciones (Wyscout, FBref, BeSoccer Pro, genérico), gráficos (cuadrantes, ranking, radar),
  libro de Excel del departamento con fórmulas, once ideal en SVG/PNG, modelo en estrella para Power BI con DAX,
  concordancia entre observadores (kappa), extracción de pantallas y transcripción de clases.
- Codificador: marca libre (tecla M) para etiquetar cualquier cosa en cualquier minuto.
- Orquestador con mapa de skills; 5 casos de evaluación nuevos (C11–C15).

## 0.2.0 · 2026-12-07 · primera versión comercial
- Licencia propietaria (LICENSE) y avisos de terceros (NOTICE.md): ECC (MIT, solo patrones), tipografías OFL.
- Metodología reescrita como marco propio (`reglas-scouting/references/metodologia.md`).
- Plantilla de referencia con jugador y clubes ficticios (`referencia_E1_ejemplo.html`).
- Sin referencias a productos ni datos internos; términos ocultos y libro de estilo configurables en `config_validador.json`.
- Marketplace privado (`.claude-plugin/marketplace.json`) para instalar y actualizar desde GitHub.
- Ajuste automático del tamaño del apellido en portada para apellidos largos.

## 0.1.0 · 2026-12-07
- 10 skills, 5 agentes, validador de informes, batería de regresión y codificador de partidos integrado.
