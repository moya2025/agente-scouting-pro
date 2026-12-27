# Cambios

## 0.8.0 · 2026-12-27 · análisis más allá del scouting y extracción diaria
- **Skill nueva `conocimiento-juego`**:
  - posiciones y roles, sistemas (cómo atacarlos y defenderlos), fases y principios, y fundamentos técnicos con sus criterios de ejecución;
  - **catálogo de deficiencias**: síntoma, dato que lo confirma, causas posibles y corrección.
- **Skill nueva `analisis-equipo`**: cualquier equipo, propio o ajeno. `perfil_equipo.py` lo compara con su liga y marca señales (cuartil peor) y fortalezas, sin conclusiones por debajo del mínimo de partidos. Añade goles por tramos, sistemas y local frente a visitante.
- **`extraccion_diaria.py`** (conectores-fuentes):
  - actualización diaria de la base local con API-Football, Football-Data, OpenFootball, ClubElo y StatsBomb;
  - prioridades dentro de la cuota, detalle en lotes de 20, relleno de huecos que se reanuda y tarea programada (Windows o cron).
- **Base de ligas**:
  - siete tablas nuevas: estadísticas por equipo y partido, alineaciones, eventos, jugadores por partido, clasificación, jugadores por temporada y exportaciones manuales;
  - órdenes `sugerir` y nuevas consultas.
- **Football-Data:** carga también `HxG`, `AxG` y el árbitro, que ahora vienen en sus CSV.
- **Semilla de 69 ligas**: segundas de Europa, Europa media y del este, África y Sudamérica.
- **Importación manual**: los CSV exportados de webs de consulta (FBref y otras) se cargan en la base.
- `analisis-individual` y el orquestador enlazan con las skills nuevas.
- **Regresión**: R14 y R15.

## 0.7.0 · 2026-12-22 · método del analista y del departamento
- **analisis-rival**:
  - el informe se ordena en diez cajas: contexto, once más probable y variantes, DAFO, jugadores clave en tres tipos, fases, transiciones, bloques, goles por zona y tipo, y ABP por tipo;
  - cada patrón del rival lleva «qué hacemos nosotros»;
  - descripción con espacios de fase (intervención, ayuda mutua, cooperación);
  - límites de duración del vídeo;
  - calendario de 1–2 semanas y versión corta cuando hay partido entre semana.
- **fase-calidad**: varios observadores por candidato, calendario de temporada, aviso de profecía autocumplida y comparación con el jugador propio del puesto.
- **datos-plataformas**:
  - control de dominancia y estilo, dobles posiciones (mínimo 45 minutos por partido), definiciones de cada proveedor y rendimiento contra los primeros clasificados;
  - referencia nueva `metricas_avanzadas.md` (qué mide cada métrica y qué dato exige).
- **reglas-scouting**: muestra insuficiente, conclusión en una frase y adaptación al destinatario.
- **Regresión**: R13 (contenido metodológico mínimo y libro de estilo).

## 0.6.0 · 2026-12-22 · conectores de fuentes gratuitas y base de ligas
- Skill nueva **conectores-fuentes**:
  - Catálogo `config/fuentes.json` con las 28 fuentes y herramientas del directorio de fuentes de fútbol, clasificadas por tipo de acceso (abierta, clave, manual, librería, herramienta), con licencia y atribución.
  - `conectar.py`: estado, plan y plan-liga sin red; preparar (registro guiado, claves en el llavero sin mostrarlas); probar; descargar; importar exportaciones manuales; abrir.
  - Sin conexión por defecto: no sale sin `--online` y confirmación, y `AGENTE_SIN_RED=1` lo bloquea todo.
  - Caché con manifiesto (sha256, licencia), cuota y paginación de API-Football. Los errores 401, 403 y 429 paran sin reintentar.
  - Adaptadores para StatsBomb Open Data, OpenFootball, Football-Data.co.uk, ClubElo, API-Football, Kaggle y SoccerNet.
  - FBref, Transfermarkt, Sofascore, FotMob, WhoScored, Understat y similares quedan como consulta y exportación manual.
- `base_ligas.py`: base SQLite con 35 ligas de interés y sus códigos por fuente.
  - Verifica los códigos y manda a revisión los que apuntan a otro país o género.
  - Carga partidos, equipos (con clave común entre fuentes) y Elo.
  - Consultas de cobertura y exportación a CSV.
- `servidor_muestras.py` y muestras ficticias en el formato de cada fuente, para el laboratorio sin internet.
- Sección `conexion` en `config/parametros.json`.
- `scouting-completo` y `datos-plataformas` enlazan con la skill nueva.
- Regresión R10 (permiso de red), R11 (5 fuentes contra muestras) y R12 (base de ligas).

## 0.5.0 · 2026-12-12 · integración de fuentes y evolución con confirmación
- Skill nueva **integracion-fuentes**: tabla maestra con ID propio, `cruzar_jugadores.py` (decisión humana → ID de
  proveedor → nacimiento + equipo → nombre parecido dentro de equipo y temporada; el dorsal solo desempata; revisión de
  dudosos y de IDs duplicados; decisiones guardadas), `unificar_unidades.py` (millas, yardas, mph, pies, texto de
  valor, fracciones) y `unificar_coordenadas.py` (Opta, Wyscout, StatsBomb, Metrica, tracking centrado → metros, con
  normalización de dirección y dibujo de validación). Laboratorio del curso con datos ficticios.
- Skill nueva **evolucionar-agente**: interpreta nuevas directrices, localiza qué cambiar, dibuja el antes y el
  después, enseña las diferencias con huella y solo aplica tras un SÍ explícito (`evolucion.py`: preparar, propuesta,
  aplicar, deshacer), con copia de seguridad, registro y pruebas. Reglas de verdad y privacidad no se relajan.
- `config/parametros.json` + `club/parametros.json`: parámetros centralizados que leen los scripts (mínimo de minutos,
  umbrales de cruce, medidas del campo…).
- reglas-scouting: regla de granularidad (no afirmar lo que el nivel del dato no permite) y paso obligado por
  integracion-fuentes con varias fuentes.
- Manual técnico (`docs/MANUAL_TECNICO.md` + copia HTML offline con diagramas en `docs/manual_html/`).
- Regresión R8 (integración) y R9 (evolución con confirmación); casos C16–C17.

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
