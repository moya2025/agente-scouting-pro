# Análisis de las fuentes (directorio de 45 filas → 28 fuentes y herramientas)

El directorio repite fuentes en varias categorías: FBref aparece 3 veces, StatsBomb 3, Football-Data 3, Sofascore 3, y Kaggle, OpenFootball, API-Football y Transfermarkt 2 cada una. Quedan **27 únicas**, más **ClubElo**, añadida porque es gratuita y sirve para comparar el nivel de ligas.

Revisado el 22-12-2026. Las condiciones de cada web pueden cambiar: antes de vender material basado en una fuente, vuelve a leerlas.

## 1. Conexión automática sin cuenta

| Fuente | Qué da | Granularidad | Cobertura útil | Uso en el agente |
|---|---|---|---|---|
| **StatsBomb Open Data** | Competiciones, partidos, eventos, alineaciones, 360 | Evento con coordenadas | Selección: LaLiga de temporadas concretas, Champions, Mundiales, Euro, Copa América, MLS, Liga F, WSL, NWSL, Liga Profesional (pocas temporadas) | xG propio, mapas de tiro, redes de pase, xT y VAEP |
| **OpenFootball** | Calendario y resultados | Partido | En 2024-25 hay archivos para Inglaterra (4 niveles), España (2), Alemania (2), Italia (2), Francia (2), Países Bajos, Portugal, Escocia, Austria, Bélgica, Turquía, Grecia y México | Calendario y resultados de respaldo; dominio público |
| **Football-Data.co.uk** | Resultados, tiros, a puerta, córners, faltas, tarjetas, cuotas | Partido | 22 divisiones europeas con estadísticas; 16 ligas extra (ARG, BRA, USA, MEX, JPN, nórdicas, POL, AUT, SUI…) solo con resultados y cuotas | Rendimiento local/visitante, rachas, modelos de resultado |
| **ClubElo** (extra) | Elo diario por club | Club y fecha | Europa, 1.ª y 2.ª división | Fuerza del rival y de la liga en una sola escala (contexto-observacion) |

## 2. Conexión automática con cuenta gratuita (la crea el usuario)

| Fuente | Registro | Clave | Límite gratuito | Uso |
|---|---|---|---|---|
| **API-Football** | dashboard.api-football.com | `APIFOOTBALL_KEY` (cabecera `x-apisports-key`) | 100 peticiones/día, sin tarjeta; no da todas las temporadas | Ligas, calendario, clasificaciones, alineaciones, eventos, estadísticas por partido y jugadores por temporada |
| **Kaggle** | kaggle.com → Settings → API | `KAGGLE_USERNAME` y `KAGGLE_KEY` | Sin límite práctico | Datasets para practicar. El agente guarda la licencia de cada uno |
| **SoccerNet** | soccer-net.org | `SOCCERNET_PASSWORD`, solo para vídeos y tras firmar el NDA | Etiquetas libres; vídeos solo para investigación | Laboratorio de visión artificial y detección de acciones |

## 3. Solo consulta manual: no se automatizan

| Fuente | Por qué | Qué hacer |
|---|---|---|
| **FBref** | Sus condiciones (Sports Reference, revisadas el 27-12-2026) piden permiso escrito para el acceso automatizado, prohíben crear bases de datos o herramientas con lo extraído y prohíben usar el contenido para dar instrucciones o *prompts* a modelos de IA. Desde el 20-01-2026 no publica estadísticas avanzadas | Exportar a mano una tabla («Share & Export») → `conectar.py importar fbref archivo.csv` → `datos-plataformas` |
| **Transfermarkt** | Sus condiciones prohíben bots y el uso para IA | Anotar en la ficha valor, contrato y agente, con fecha |
| **Sofascore, FotMob, WhoScored** | Sin acceso automatizado autorizado; bloquean bots | Consultar la forma reciente y las alineaciones |
| **Understat** | Sin API oficial | Contrastar a mano goles frente a xG. El xG propio se calcula con StatsBomb |
| **Opta Analyst** | Contenido editorial | Inspiración para comunicar datos |
| **WorldFootball.net, StatBunker, Soccerway, Flashscore** | Sin acceso automatizado autorizado | Consulta. Para automatizar se usan football-data, OpenFootball o API-Football |

## 4. Librerías

| Librería | Se usa | No se usa |
|---|---|---|
| **soccerdata** (Python) | Lectores `MatchHistory` (football-data) y `ClubElo` | Lectores de FBref, Sofascore, WhoScored, FotMob y Understat |
| **penaltyblog** (Python) | Modelos Poisson, Dixon-Coles y ratings sobre datos de football-data u OpenFootball | Sus extractores de webs restringidas |
| **worldfootballR** (R) | — | Lee sobre todo FBref, Transfermarkt y Understat |

## 5. Herramientas de análisis y presentación

| Herramienta | Nota |
|---|---|
| Python, R | Las comprueba `preparar`. R es opcional |
| Power BI Desktop | Gratuito, solo Windows. Lee los CSV de `base_ligas.py exportar` |
| **Tableau Public** | **Todo lo que guardas queda público.** Nunca uses datos del club ni informes internos |
| Flourish, Datawrapper | En la nube: sube solo datos agregados y publicables |

## Qué fuente cubre cada necesidad (orden de preferencia en `plan-liga`)

| Necesidad | 1.ª opción | 2.ª | 3.ª |
|---|---|---|---|
| Resultados | football-data | OpenFootball | API-Football |
| Estadísticas de partido | football-data | API-Football | — |
| Clasificación | API-Football | (se calcula con resultados) | — |
| Jugadores por temporada | API-Football | exportación manual de FBref | — |
| Eventos con coordenadas | StatsBomb | — | — |
| Nivel de rival y liga | ClubElo | — | — |
| Mercado y contrato | consulta manual en Transfermarkt | — | — |
