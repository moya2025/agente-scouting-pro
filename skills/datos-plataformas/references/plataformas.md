# Plataformas: qué ofrecen y cómo se exporta

| Plataforma | Qué ofrece | Exportar | Notas |
|---|---|---|---|
| Wyscout (Hudl) | Vídeo de cada acción, estadísticas por partido y temporada, Advanced search, rankings, shadow team, informes PDF de partido (formaciones, recuperaciones/pérdidas por zonas, xG, PPDA), XML (Sportscode, jugador, equipo, tiempo efectivo) | Estadísticas → elegir columnas → **Exportar en Excel**; Advanced search → Exportar en Excel; partido → XML / vídeo | Licencia del usuario |
| Hudl InStat | Estadísticas con vídeo enlazado, selector de parámetros, recopilación de vídeo por acción, mapas de tiro, similares | Tablas y vídeo según licencia | Parte de Hudl desde 2022 |
| Hudl StatsBomb | Eventos avanzados; Open Data gratuito (no comercial) con xG por tiro | API / Open Data (JSON) | Base para modelo de xG propio |
| BeSoccer Pro | ~208.000 jugadores, ELO, potencial, búsqueda por perfil y posicionamiento, trayectoria, lesiones, similares, infografías | Selección de columnas, gráficas, informes | Suscripción |
| FBref | Tablas de equipos y jugadores | **Share & Export → Excel / CSV** (cabecera doble: `header=1`) | Desde el 20-01-2026 solo estadísticas básicas |
| Understat | xG/xA en 5 grandes ligas + liga rusa desde 2014/15 | Consulta | Respetar condiciones antes de automatizar |
| Transfermarkt | Contratos, valores, trayectorias | Consulta | Citar fecha del valor |
| Gesdep | Gestión de club: jugadores, partidos, entrenamientos, médico, scouting | Informes propios | Clubes modestos y cantera |
| LincePlus | Observación sistemática de vídeo (criterios y categorías, varios observadores) | Registros | Gratis y de código abierto |
| Alebia Analytics | Cuadros Power BI sobre datos de proveedores: scouting, dispersión, similares | Visual | Inspiración para `powerbi-scouting` |

## Detalle por plataforma (curso, partes 2 y 3)

### Wyscout
- **Equipo → Estadísticas → Exportar en Excel**: una fila por partido + «Promedio» del equipo y de sus adversarios. Filtros: casa/fuera, situación de marcador (ventaja, empate, desventaja), franja de minutos, competición, últimos N.
- **Jugador → Estadísticas**: por 90 o total, por posición específica jugada, filtros de contexto (incluido «jugando con amonestación»), elegir columnas → Excel.
- **Búsqueda avanzada**: competiciones, temporada, posición, edad, valor de mercado (Transfermarkt), vencimiento de contrato, nacionalidad + umbrales por 90; muestra cuántos jugadores quedan con cada filtro → Excel con todos los jugadores.
- **No** descarga en un solo archivo las estadísticas de todos los equipos de una liga.
- Informes PDF de partido: **prepartido** (once y formación habituales, comparativas, recuperaciones y pérdidas en 12 zonas, finalización, mejores jugadores, glosario) y **postpartido** (posiciones medias, formaciones por franjas, dinámica de xG, posesión, precisión, intensidad de presión, ataques por banda, duelos aéreos por zona).
- XML de coordenadas por partido (Sportscode, jugador, equipo, tiempo efectivo).
- Flujo de scout: pin → lista → playlist vinculada al jugador → dibujos sobre el vídeo → informe en el área de scouting con los partidos vistos. Shadow team exportable a PDF. Talent Center para jóvenes que debutan.

### InStat (Hudl)
- Índice InStat (rendimiento propio) por equipo y jugador; equipos en total o promedio con ~108 parámetros (xG, xG en contra, xG neto, xG por tiro y por gol, entradas a último tercio y área).
- Jugadores en total, por partido o por 90; **porteros separados** con métricas propias; **árbitros**.
- Mapas de tiros con xG por disparo y filtros (jugador, pie, cabeza, resultado); ABP con lanzador y rematador; comparar equipos y jugadores; **similares con % de similitud**; habilidades.
- Exporta la liga entera de equipos y jugadores (PDF o Excel). Convenio con la RFEF (según el curso): gratis para clubes de 2.ª RFEF hacia arriba.

### BeSoccer Pro
- Métricas propias: **ELO** (trayectoria e impacto de sus acciones), **potencial**, **REAP** (rendimiento frente a su población: misma posición, edad y liga similar; > 1,5 destaca, 1–1,5 a tener en cuenta, < 1 no destaca; se actualiza cada semana) y **valor de mercado propio** (rendimiento + fin de contrato).
- Filtros diferenciales: histórico de competición, histórico de equipo, entrenador, estilo principal (por mapa de calor), lateralidad de participación, agente, lugar de nacimiento, excluir paso por un club, salario estimado, elegibilidad post-Brexit, internacional en inferiores.
- **Listas** (selección manual y editable por el grupo) frente a **búsquedas guardadas** (vivas: se recalculan y sirven de alertas).
- Partidos del jugador filtrados por contexto (casa/fuera, rival superior/igualado/inferior, ganando/perdiendo, titular/suplente). Notas fechadas e informes con formulario configurable.
- Cobertura: métricas propias hasta 3.ª/División de Honor; avanzadas en España hasta 2.ª RFEF.

### Alebia Analytics
- Búsqueda avanzada, clasificación de perfil por algoritmo (p. ej. lateral ofensivo frente a defensivo según centros, pases y regates), comparación entre ligas, dispersión (goles/90 frente a xG/90), rankings y alarmas, similares.

### FBref
- Share & Export → «Get table as CSV» o «Get as Excel Workbook» (abrir y «Guardar como» libro de Excel). `header=1`; sufijo `.1` = por 90; glosario en la propia página.
- Según el curso, los datos eran de StatsBomb; después, de Opta. **Desde el 20-01-2026 solo hay estadísticas básicas.**

### Gesdep · Excel · LincePlus · Power BI
- Gesdep: módulo de scouting con veredicto y varios informes por jugador; el entrenador marca rivales destacados tras cada partido.
- Excel: base de datos, control de partidos, once del mes, goles piramidales (`excel-scouting`).
- LincePlus: instrumento de criterios y categorías, registro al terminar la acción, exportación del instrumento y de los datos (`observacion-sistematica`).
- Power BI Desktop: gratuito, solo Windows (`powerbi-scouting`).
