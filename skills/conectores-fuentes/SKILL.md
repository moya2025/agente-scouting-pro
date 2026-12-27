---
name: conectores-fuentes
description: Conecta el agente con fuentes de datos de fútbol gratuitas y abiertas (StatsBomb Open Data, OpenFootball, Football-Data.co.uk, ClubElo, API-Football, Kaggle, SoccerNet), guarda lo descargado en una caché local con manifiesto y mantiene una base de datos de ligas de interés con extracción diaria programable. El agente trabaja sin conexión y pide permiso antes de conectarse. Esta skill debe usarse cuando el usuario pide “conéctate a…”, “descarga los datos de la liga…”, “qué fuentes tenemos”, “prepara las fuentes”, “base de datos de ligas”, “extracción diaria”, “actualiza la base todos los días”, “necesito datos para el informe”, cuando otra skill necesita datos que no están en la caché, o cuando el usuario pasa una exportación manual (FBref, notas de Transfermarkt).
---

# Conectores de fuentes y base de ligas

Aplica `reglas-scouting`. Todo funciona sin conexión salvo el momento de descargar, y ese momento **siempre lo autoriza el usuario**.

Scripts en `${CLAUDE_PLUGIN_ROOT}/skills/conectores-fuentes/scripts/`:
- `conectar.py`: catálogo, estado, plan, preparar, probar, descargar, importar, abrir.
- `base_ligas.py`: base SQLite `datos/ligas.sqlite` (sembrar, resolver, cargar, consultar, exportar).
- `servidor_muestras.py`: sirve las muestras locales como si fueran las fuentes (laboratorio y pruebas sin internet).

Catálogo de fuentes: `${CLAUDE_PLUGIN_ROOT}/config/fuentes.json`. El análisis de cada fuente está en `references/fuentes.md`.

## Los cinco tipos de acceso

| Acceso | Fuentes | Qué hace el agente |
|---|---|---|
| **abierta** | StatsBomb Open Data, OpenFootball, Football-Data.co.uk, ClubElo | Descarga directa, sin cuenta |
| **clave** | API-Football (100 peticiones/día gratis), Kaggle, SoccerNet (vídeos con NDA) | Descarga con la clave del usuario, leída del llavero del sistema o de variables de entorno |
| **manual** | FBref, Transfermarkt, Sofascore, FotMob, WhoScored, Understat, Opta Analyst, WorldFootball.net, StatBunker, Soccerway, Flashscore | Abre la web para consultar y recibe exportaciones con `importar`. **Nunca las extrae de forma automática**: sus condiciones no lo permiten |
| **libreria** | soccerdata, penaltyblog, worldfootballR | Solo con lectores de fuentes permitidas (soccerdata: MatchHistory y ClubElo; penaltyblog: sus modelos). worldfootballR no se usa de forma automática |
| **herramienta** | Python, R, Power BI, Tableau Public, Flourish, Datawrapper | Comprueba si están instaladas y avisa: Tableau Public publica todo en abierto; Flourish y Datawrapper están en la nube |

## Flujo cuando un informe necesita datos

1. **Mirar sin conexión qué hay:**
   ```
   python conectar.py estado --json
   python conectar.py plan-liga --liga ES1 --temporada 2024-25 --necesito resultados,estadisticas_partido,jugadores,eventos,elo
   ```
   `plan-liga` usa la base de ligas para elegir la fuente de cada necesidad y dice cuántas descargas faltan y qué claves faltan. Trae ya escrita la pregunta para el usuario.
2. **Si falta algo, pregunta una sola vez**, con fuentes y número de descargas. Por ejemplo: «Para el informe necesito conectarme a football-data y StatsBomb (19 descargas; lo demás está en caché). ¿Me conecto?». Si faltan claves, dilo en la misma pregunta.
3. **Con un sí**, descarga con `--online --si`. `--si` solo se pasa cuando el usuario ya ha dicho que sí en el chat:
   ```
   python conectar.py descargar football-data temporada --codigo SP1 --temporada 2024-25 --online --si
   python conectar.py descargar statsbomb partidos --competicion 11 --temporada 2020-21 --online --si
   python conectar.py descargar statsbomb eventos  --competicion 11 --temporada 2020-21 --max-partidos 20 --online --si
   python base_ligas.py cargar
   ```
4. **Con un no**, trabaja con la caché y las exportaciones manuales, y cuenta en una línea qué parte del informe queda sin dato.
5. **Pasa a las demás skills** lo cargado: `datos-plataformas` para p90 y grupos de comparación, `integracion-fuentes` para cruzar jugadores y unificar coordenadas, `powerbi-scouting` con `base_ligas.py exportar partidos`.

Si una descarga se para (clave rechazada, error 429, cuota agotada, temporada fuera del plan gratuito), **no se insiste ni se buscan rodeos**: se explica y se sigue sin ese dato.

## Primera puesta en marcha (una vez por ordenador)

```
python -m pip install keyring          # guarda las claves en el llavero de Windows o macOS, nunca en archivos
python conectar.py preparar --todas --instalar
python conectar.py probar --todas --online
python base_ligas.py sembrar
python base_ligas.py resolver
```

`preparar` abre cada página de registro, explica dónde está la clave y la pide sin mostrarla. **Las cuentas las crea el usuario:** el agente no se registra en su nombre ni acepta condiciones por él. Para el resto de fuentes no hace falta cuenta.

## Base de datos de ligas de interés

- **Semilla:** 69 ligas: las cinco grandes y sus segundas; otras segundas europeas (Portugal, Países Bajos, Bélgica, Turquía, Austria, Suiza, Dinamarca, Suecia, Noruega, Polonia, Escocia); primeras de Europa media y del este; las mejores de África (Egipto, Marruecos, Sudáfrica, Argelia, Túnez, Nigeria) con las copas CAF; Sudamérica (Argentina y Brasil con sus segundas, Uruguay, Colombia, Libertadores y Sudamericana); y MLS, Liga MX, Japón, UEFA y dos ligas femeninas. Los códigos de API-Football nuevos entran como **propuestos**: `resolver` los verifica con la lista de ligas de la API, y `sugerir --liga X` enseña las candidatas si alguno no cuadra. Lleva los códigos de cada fuente. Cada club la cambia copiando `assets/ligas_interes.csv` a `club/ligas_interes.csv`, o con `evolucionar-agente`.
- **Verificación con `resolver`:** comprueba cada código con lo ya descargado. Un código que apunta a otro país o a otro género va a **revisión**, igual que en el cruce de jugadores, y lo decide una persona.
- **Carga con `cargar`:** llena las tablas `partidos`, `equipos` (con su clave para unir fuentes; los alias del club van en `club/equipos_alias.csv`) y `elo`.
- **Consultas:**
  - `consultar ligas`: códigos por fuente; ✓ verificado, ? a revisión.
  - `consultar cobertura`: partidos por liga, temporada y fuente.
  - `consultar partidos`, `consultar equipos` y `consultar elo`.
  - `sql "SELECT …"` para consultas libres.
  - `exportar partidos` genera un CSV para Power BI o Excel.

Modelo de tablas y ejemplos de consulta: `references/base_ligas.md`.

## Extracción diaria (todas las ligas de interés)

`scripts/extraccion_diaria.py` actualiza la base cada día con las fuentes autorizadas:
- `plan`: sin red, muestra lo que haría hoy.
- `ejecutar --online --si`: descarga y carga la base.
- `estado`: últimas extracciones y huecos pendientes.
- `programar [--crear]`: crea la tarea diaria de Windows o da la línea de cron.

Prioridades dentro de la cuota de API-Football (`conexion.api_football_max_dia` menos `extraccion.reserva_api`):
1. Los partidos de ayer y de hoy, con **una petición por fecha para todo el mundo**.
2. El **detalle** de los terminados (estadísticas, alineaciones, eventos y jugadores), en **lotes de 20 por petición**.
3. La clasificación de las ligas que jugaron.
4. Con lo que sobre: el calendario de la temporada, el detalle de partidos ya jugados y los jugadores por temporada. Este paso se reanuda al día siguiente donde lo dejó.

Football-Data, OpenFootball y ClubElo no gastan cuota y se refrescan una vez al día.

Reglas:
- Si el plan gratuito no cubre una temporada, se anota («sin acceso en tu plan») y se sigue con el resto.
- Crear la tarea programada es el permiso del usuario para conectarse a diario. Por eso la tarea lleva `--si`, y la clave nunca va escrita en ella.
- `AGENTE_SIN_RED=1` sigue bloqueándolo todo.

**Webs de consulta manual** (FBref, Transfermarkt, Sofascore, FotMob, WhoScored, Understat, Opta Analyst, WorldFootball, StatBunker, Soccerway, Flashscore):
- No se automatizan, porque sus condiciones lo prohíben o bloquean los bots.
- Lo que el usuario exporte a mano entra con `conectar.py importar FUENTE archivo.csv`, queda en la tabla `datos_manuales` y se consulta con `base_ligas.py consultar manual` o con `sql` y `json_extract`.

## Reglas de esta skill

- **Sin conexión por defecto** (`conexion.modo = offline`). Sin `--online` no sale nada a internet, y sin confirmación (o `--si`) tampoco. `AGENTE_SIN_RED=1` bloquea la red del todo, útil en aulas y en clubes con datos sensibles.
- **Las claves nunca se guardan** en archivos, logs, el manifiesto ni el repositorio. Solo viven en el llavero o en variables de entorno.
- **Caché primero:** lo descargado no se vuelve a pedir salvo con `--refrescar`. Hay una pausa entre peticiones (`conexion.pausa_segundos`) y un tope diario de API-Football (`conexion.api_football_max_dia`, 90 de 100).
- **Trazabilidad:** cada archivo deja una línea en `datos/manifiesto.csv` (fecha, URL sin clave, sha256, licencia). La atribución de cada fuente está en el catálogo.
- **Granularidad:** football-data y OpenFootball son partido a partido; StatsBomb son eventos con coordenadas. xG, xT, PPDA o VAEP **solo** se calculan con StatsBomb (ver `integracion-fuentes`).
- **Cobertura de StatsBomb:** los datos abiertos de StatsBomb son una selección (en LaLiga, temporadas con partidos concretos). Comprueba con `consultar cobertura` antes de prometer un análisis por eventos.
- **Material del curso:** los datasets de Kaggle sin licencia abierta, y los que proceden de webs que no permiten extraer datos, solo se usan para practicar. No van en material que se venda.
- **Nada de scraping de webs que lo prohíben** ni de rodear bloqueos, aunque se pida: se ofrece la fuente autorizada que cubre lo mismo, o la exportación manual.
- **Nueva fuente:** se añade al catálogo con `evolucionar-agente`, y solo se pone en `abierta` o `clave` si sus condiciones permiten el acceso automático.
