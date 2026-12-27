# Agente Scouting Pro · Manual técnico

Versión del manual: 1.1 · 22/12/2026 · para agente-scouting **v0.6.0**  
Autor: Luis Mariano Moyano · Uso interno y soporte técnico

Este manual explica cómo está construido el agente, cómo instalarlo y ejecutarlo en un ordenador propio, y cómo responder a preguntas técnicas y funcionales. Cada apartado tiene dos tipos de nota:

- **Funcional** (recuadro azul): lo que hace y por qué importa para un departamento de scouting.
- **Técnico** (recuadro gris): cómo está hecho, de qué depende y dónde puede fallar.

El manual de uso para scouts (fichas de cada skill con ejemplos) está en el proyecto: `scouting/agente/MANUAL_SKILLS.md`.

---

## 0. En una frase
Un **plugin de Claude** con 28 skills (instrucciones especializadas), 5 subagentes y 21 scripts de Python. Hace el trabajo de un departamento de scouting: investigar, analizar datos y vídeo, redactar informes, evaluarlos y aprender de las correcciones, con reglas de verdad y privacidad que no se pueden saltar.

> **Funcional** · La IA razona y redacta; los scripts calculan, convierten y validan. Lo que tiene que ser exacto (por 90, cruces, coordenadas, validación) no lo hace la IA de memoria, lo hace un script que se puede repetir.

> **Técnico** · Formato de plugin de Claude Code (`.claude-plugin/plugin.json` + `marketplace.json`), skills en `skills/*/SKILL.md` con frontmatter YAML y subagentes en `agents/*.md`. Patrones de ECC (Everything Claude Code, MIT): reglas, memoria, orquestador con recuperación iterativa, bucle generador–evaluador, consejo, evals y aprendizaje continuo.

---

## 1. Mapa conceptual

```mermaid
mindmap
  root((Agente Scouting Pro))
    Base
      reglas-scouting
      ficha-club
      config/parametros.json
    Proceso
      fase-cantidad
      fase-calidad
      seguimiento-jugador
    Jugador
      investigacion-jugador
      analisis-individual
      perfil-persona
      talento-cantera
      contexto-observacion
    Equipo
      analisis-rival
      once-ideal
      departamento-scouting
    Datos
      datos-plataformas
      integracion-fuentes
      excel-scouting
      powerbi-scouting
    Video
      videoanalisis-scouting
      observacion-sistematica
    Informes y calidad
      informe-scouting-jugador
      evaluar-informe
      consejo-veredicto
      evals-agente
    Evolucion
      aprendizaje-scout
      evolucionar-agente
      ingesta-clases
    Orquestador
      scouting-completo
```

| Capa | Qué es | Archivos |
|---|---|---|
| Reglas | Lo que el agente cumple siempre (verdad, fuentes, privacidad, estilo, granularidad) | `skills/reglas-scouting/` |
| Memoria del club | Modelo de juego, perfiles, escala, botonera, parámetros | `club/ficha_club.md`, `club/botonera_club.json`, `club/parametros.json` |
| Especialistas | Subagentes con contexto propio | `agents/*.md` |
| Skills | Conocimiento y procedimiento por tema | `skills/*/SKILL.md` + `references/` |
| Herramientas | Scripts deterministas y páginas offline | `skills/*/scripts/`, `skills/*/assets/` |
| Calidad | Validador, rúbrica, consejo, regresión, casos | `evaluar-informe`, `consejo-veredicto`, `evals-agente` |
| Evolución | Correcciones → instintos → cambios confirmados | `aprendizaje-scout`, `evolucionar-agente` |

---

## 2. Arquitectura

```mermaid
flowchart TB
  U[Usuario: scout, analista, DD] -->|lenguaje natural| C[Claude: Claude Code o escritorio]
  C -->|carga según la petición| SK[Skills SKILL.md]
  C -->|delegación| AG[Subagentes: investigador, analista-datos, analista-video, redactor, evaluador]
  SK --> SC[Scripts Python y páginas HTML]
  AG --> SC
  SC <--> WD[(Carpeta de trabajo: club/, jugadores/, partidos/, exportaciones/)]
  C <--> WEB[(Web pública: solo investigación)]
  SK -.lee.-> CFG[config/parametros.json]
  WD -.manda sobre.-> CFG
```

> **Funcional** · El usuario habla con Claude; Claude decide qué skill aplica. Los datos del club se quedan en la carpeta de trabajo del usuario.

> **Técnico** · Las skills se cargan por *progressive disclosure*: Claude ve el nombre y la descripción de cada una y solo lee el `SKILL.md` completo (y sus `references/`) cuando la petición encaja. Los subagentes tienen su propia ventana de contexto. El evaluador **no ve la conversación** para no anclarse en el borrador. Los scripts son Python estándar y se pueden ejecutar sin IA.

### Estructura del repositorio
```
agente-scouting-pro/
├── .claude-plugin/plugin.json        manifiesto (nombre, versión, licencia)
├── .claude-plugin/marketplace.json   marketplace privado «scouting-pro»
├── agents/                           5 subagentes
├── skills/                           28 skills (SKILL.md + references/ + scripts/ + assets/)
├── config/parametros.json            parámetros por defecto
├── docs/                             MANUAL_TECNICO.md (este), MANUAL_SKILLS.md
├── CHANGELOG.md · README.md · LICENSE · NOTICE.md
```

---

## 3. Flujo de procesos

### 3.1 Encargo completo (orquestador `scouting-completo`)
```mermaid
flowchart LR
  P[Petición] --> E[Encargo explícito: tipo, sujeto, club, material]
  E --> F[Lee ficha-club y reglas]
  F --> I[investigador-jugador]
  F --> D[analista-datos]
  F --> V[analista-video]
  I --> R[redactor-informes]
  D --> R
  V --> R
  R --> EV{evaluador-informes}
  EV -->|NO APTO: correcciones| R
  EV -->|APTO| CV{¿veredicto dudoso?}
  CV -->|sí| CO[consejo-veredicto: 3 voces]
  CV -->|no| ENT[Entrega + seguimiento]
  CO --> ENT
  I -.hueco que cambia el veredicto: máx. 3 ciclos.-> I
```

> **Funcional** · Igual que un departamento: el jefe reparte, cada especialista entrega su parte, alguien redacta y otro revisa. Nada se entrega sin pasar la revisión.

> **Técnico** · Recuperación iterativa con un máximo de 3 ciclos de preguntas al investigador (`proceso.max_ciclos_investigacion`). Bucle generador–evaluador con un máximo de 3 iteraciones (`proceso.max_iteraciones_evaluador`). APTO = media de la rúbrica ≥ 4 y criterios críticos ≥ 4. Contrato de observación en cada paso: `status, summary, checks, next_actions, artifacts`.

### 3.2 Ciclo de temporada
```mermaid
flowchart LR
  A[Cantidad · ago–dic: ver mucho, filtrar, 10 por puesto] --> B[Calidad · ene–abr: 6–7 visionados, cruces, lista corta 15–20]
  B --> C[Decisión · may–jun: perfil, economía, adaptación]
  C --> D[Auditoría anual del proceso]
  D --> A
```

### 3.3 Evolución del agente (siempre con confirmación)
```mermaid
sequenceDiagram
  participant U as Usuario
  participant A as Agente (evolucionar-agente)
  participant S as evolucion.py
  U->>A: «A partir de ahora mínimo 600 minutos»
  A->>A: Entender, localizar archivos, calcular impacto
  A->>S: preparar + escribir propuesta en .evolucion/<id>/
  S-->>A: PROPUESTA.md (esquema, diff, huella)
  A->>U: Esquema antes/después + diferencias + «¿Aplico?»
  alt SÍ explícito
    U->>A: SÍ
    A->>S: aplicar --confirmacion SI --huella X --pruebas
    S-->>A: copia de seguridad, aplicado, registro, regresión
    A->>U: Hecho + cómo deshacer
  else cualquier otra respuesta
    A->>U: No se aplica nada
  end
```

> **Funcional** · Cualquiera puede adaptar el agente con sus palabras. Nunca cambia solo.

> **Técnico** · La *huella* es un SHA-256 (12 caracteres) del diff mostrado. Si la propuesta cambia después de enseñarla, `aplicar` se niega. Copia de seguridad en `.evolucion/<id>/respaldo/` y registro en `evolucion/REGISTRO.md`. `deshacer` también pide confirmación. Prueba R9.

---

## 4. Flujo de datos

```mermaid
flowchart TB
  subgraph Fuentes
    W[Wyscout / InStat / BeSoccer export Excel]
    FB[FBref CSV/Excel]
    SB[StatsBomb Open Data eventos]
    TR[Tracking / GPS]
    MV[Vídeo propio .mp4]
    WEB[Web pública]
  end
  W --> N[normalizar_exportacion.py]
  FB --> N
  N --> IF[integracion-fuentes: cruzar_jugadores, unificar_unidades, unificar_coordenadas]
  SB --> IF
  TR --> IF
  IF --> M[(Modelo homogéneo: ID propio, unidades y coordenadas comunes)]
  M --> G[graficos_scouting.py: cuadrantes, ranking, radar]
  M --> X[excel_scouting.py]
  M --> PB[modelo_powerbi.py]
  MV --> COD[CODIFICADOR.html] --> EVT[eventos.csv] --> CL[exportar_clips.py: clips + videoinforme]
  EVT --> K[concordancia.py: kappa]
  WEB --> DOS[dossier.md con fuente y fecha]
  G --> INF[Informe HTML]
  DOS --> INF
  CL --> INF
  INF --> PDF[herramientas_informe.py render] --> VAL[validar_informe.py] --> RUB[Rúbrica del evaluador]
```

| Etapa | Entrada | Salida | Regla que protege |
|---|---|---|---|
| Normalizar | Excel/CSV de plataforma | `*_normalizado.csv` + `*_calidad.json` (+ `*_resumen.csv`) | Columnas canónicas, por 90 con mínimo de minutos, filas de promedio apartadas |
| Integrar | Varias fuentes | `cruce/` + datos convertidos + dibujo | ID propio; el dorsal no es ID; revisión humana de dudosos; unidades y coordenadas comunes |
| Analizar | CSV normalizado | PNG con población y fuente al pie | Sin percentiles entre ligas; un solo modelo de xG por comparación |
| Vídeo | .mp4 propio | `eventos.csv`, clips, videoinforme | Solo vídeo con derecho de uso; la IA propone, el analista decide |
| Informe | dossier + datos + vídeo | HTML → PDF | Consta frente a lectura; cada cifra con fuente y corte |
| Calidad | PDF | APTO / NO APTO | Validador automático + rúbrica de 8 criterios |

> **Técnico** · Todos los scripts devuelven un JSON con `status` (ok / aviso / error), `summary`, `checks`, `next_actions` y `artifacts`, y un código de salida distinto de 0 si hay error. Así el agente (o un pipeline) sabe qué hacer después sin interpretar texto.

---

## 5. Instalación local (Windows, paso a paso)

### 5.1 Requisitos
| Pieza | Para qué | Obligatorio |
|---|---|---|
| Python 3.10+ (64 bits) | Todos los scripts | Sí |
| `pandas openpyxl matplotlib` | Datos, Excel, gráficos | Sí |
| ffmpeg | Clips, videoinforme, transcripción | Para vídeo |
| Chrome o Edge | Codificador offline | Para vídeo |
| `playwright` + Chromium | Render de PDF y test del codificador | Para informes PDF |
| poppler (`pdftotext`, `pdftoppm`) | Validador sobre PDF | Recomendado |
| `faster-whisper`, `imageio-ffmpeg` | Transcribir clases | Opcional |
| `rapidfuzz` | Cruce de nombres más fino (si no, usa difflib) | Opcional |
| Git + cuenta de GitHub con acceso al repo | Clonar y actualizar | Sí (repo privado) |
| Claude Code o Claude escritorio | Usar el agente con IA | Para el modo con IA |

### 5.2 Comandos (PowerShell **normal**, no como administrador)
```powershell
# 1. Carpeta de trabajo
mkdir "D:\ScoutingPro"; cd "D:\ScoutingPro"

# 2. Clonar el agente (repositorio privado: inicia sesión con tu cuenta)
git clone https://github.com/moya2025/agente-scouting-pro.git

# 3. Entorno de Python propio (evita Pythons rotos o ajenos)
python -m venv venv           # si «python» no existe: winget install -e --id Python.Python.3.12
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install pandas openpyxl matplotlib playwright rapidfuzz imageio-ffmpeg
.\venv\Scripts\python.exe -m playwright install chromium

# 4. ffmpeg (si no lo tienes)
winget install -e --id Gyan.FFmpeg      # cierra y vuelve a abrir PowerShell

# 5. Comprobar
.\venv\Scripts\python.exe agente-scouting-pro\skills\evals-agente\scripts\regresion.py
```
Esperado: R1–R9 en `PASS^1`. Sin Playwright o ffmpeg, R3 y R4 salen como OMITIDA.

### 5.3 Conectar el agente a Claude
- **Claude Code** (terminal, dentro de `D:\ScoutingPro`):
  ```
  /plugin marketplace add moya2025/agente-scouting-pro      # desde GitHub
  /plugin marketplace add D:\ScoutingPro\agente-scouting-pro # o desde tu clon local
  /plugin install agente-scouting@scouting-pro
  ```
  Para actualizar: `/plugin marketplace update scouting-pro`.
- **Claude escritorio o web:** instala el archivo `agente-scouting.plugin` desde la tarjeta del archivo.

> **Técnico** · El plugin instalado vive en la caché de Claude y se sobrescribe al actualizar. Por eso las personalizaciones van en la carpeta del club (`club/`) y los cambios de código en tu clon del repo. Después se publica una versión nueva y se reinstala.

### 5.4 Carpeta de trabajo
```
D:\ScoutingPro\
├── agente-scouting-pro\        clon del agente (código)
├── venv\                        Python del agente
├── club\                        ficha_club.md · botonera_club.json · parametros.json · maestro.csv · equipos_alias.csv
├── jugadores\<apellido>\        dossier.md · seguimiento.md · datos.md · video.md · informes\
├── partidos\<fecha_rival>\      partido.mp4 · eventos.csv · clips\ · videoinforme.mp4
├── exportaciones\               Excel/CSV de plataformas
├── integracion\                 fuentes.md · cruce_<proveedor>\ · datos convertidos
├── departamento\                Excel de scouting · cuadros de mando · onces
└── evolucion\REGISTRO.md        cambios aplicados al agente o al club
```

### 5.5 Problemas típicos en Windows (ya vistos)
| Síntoma | Causa | Solución |
|---|---|---|
| `Could not find platform independent libraries <prefix>` / `No module named pip` | `py` apunta a un Python ajeno o roto (p. ej. el de un runner de CI) | Usa el venv: `.\venv\Scripts\python.exe` |
| «Una directiva de Control de aplicaciones bloqueó este archivo» al importar `av` | Smart App Control bloquea DLL sin firmar (PyAV) | `transcribir.py` decodifica con ffmpeg (`imageio-ffmpeg`). No desactives la protección |
| `The requested operation is not permitted from an administrator context` en winget | PowerShell abierto como administrador | Abre PowerShell normal o instala por `pip` |
| `cd` falla con espacios | Ruta sin comillas | `cd "D:\curso scouting\grabaciones"` |
| `FileNotFoundError: [WinError 2]` al cortar clips o transcribir | No hay ffmpeg en el PATH | Instálalo y reabre PowerShell, o `pip install imageio-ffmpeg` |

---

## 6. Modos de ejecución

| Modo | Qué funciona | Cómo |
|---|---|---|
| **A · Con Claude** | Todo: razonar, investigar, redactar, decidir, orquestar | Lenguaje natural en Claude Code o escritorio, con la carpeta de trabajo abierta |
| **B · Manual, sin IA** | Todos los scripts y el codificador | Comandos de la sección 7, con el Python del venv |
| **C · Híbrido** | Codificas y cortas sin conexión; Claude razona después sobre tus archivos | B sin internet + A cuando hay conexión |

> **Funcional** · Lo que es herramienta funciona sin internet; lo que es juicio necesita a Claude; lo que es buscar fuera necesita la web.

---

## 7. Skills: qué hacen y cómo se ejecutan

Convención de los comandos: `PY = .\venv\Scripts\python.exe` y `S = agente-scouting-pro\skills`.

### 7.1 Base
**`reglas-scouting`** · Normas que mandan sobre todo lo demás.
- Funcional: no inventar, cifra con fuente y corte, consta frente a lectura, privacidad y menores, derechos de vídeo y foto, estilo, granularidad, el dato filtra pero no decide.
- Técnico: sin script. La aplican el validador (`config_validador.json`) y la rúbrica. Las secciones 1–3 no se pueden relajar (`evolucionar-agente` lo bloquea).
- Pídelo así: se carga sola · «¿qué reglas sigues?».

**`ficha-club`** · Memoria del club.
- Funcional: identidad, modelo de juego, perfiles por puesto (imprescindibles, deseables, descartantes), escala, condiciones de la búsqueda, botonera.
- Técnico: archivos `club/ficha_club.md` y `club/botonera_club.json`. Plantilla y ejemplo ficticio en `references/`.
- Pídelo así: «configura mi club», «el perfil del central que buscamos».

### 7.2 Orquestación
**`scouting-completo`** · Orquestador (ver 3.1).
- Pídelo así: «informe completo de X para mi club», «necesito un lateral izquierdo sub-23».
- Técnico: lanza subagentes en paralelo cuando no dependen entre sí. Mapa de skills en la sección 0 de su `SKILL.md`.

### 7.3 Proceso
**`fase-cantidad`** · Ver mucho y filtrar.
- Funcional: plan semanal sin solapes, hojas de partido, embudo trazable, búsquedas vivas, 10 por puesto.
- Manual: `PY S\excel-scouting\scripts\excel_scouting.py --salida departamento\SCOUTING.xlsx` (hojas Control de partidos y Supervisión).

**`fase-calidad`** · Contrastar.
- Funcional: 6–7 visionados en contextos distintos, un informe por partido, fiabilidad intra e interobservador, lista corta.
- Manual: concordancia (ver `observacion-sistematica`).

**`seguimiento-jugador`** · Expediente vivo.
- Funcional: entradas fechadas, tendencia (últimas 3), criterios de cambio de veredicto, alertas, parte mensual.
- Técnico: Markdown en `jugadores/<apellido>/seguimiento.md` con formato en `references/formato_expediente.md`. Puede programarse como tarea mensual.

### 7.4 Jugador
| Skill | Funcional | Técnico / modo |
|---|---|---|
| `investigacion-jugador` (subagente `investigador-jugador`) | Dossier con fuente y fecha por dato, discrepancias y huecos | Web pública; no rodea bloqueos ni hace scraping prohibido |
| `analisis-individual` | Cuatro bloques, tres factores, veredicto A/B/C y potencial | Juicio de Claude con la ficha del club |
| `perfil-persona` | Trayectoria, entorno, adaptación, lesiones públicas | Solo información pública y profesional |
| `talento-cantera` | Edad relativa, maduración, biobanding, juego deliberado, especialización | Reglas de menores reforzadas |
| `contexto-observacion` | Contextos a cubrir (casa/fuera, rival, marcador, rol, liga) | Usa el campo `contexto` del codificador |

### 7.5 Equipo y departamento
**`analisis-rival`** · Fases, goles por carril, ABP, zonas, portero rival, plan de partido.
- Manual: hoja «Registro de goles» del Excel + `exportar_clips.py` agrupado por fase.

**`once-ideal`** · Onces y plantilla fantasma.
- Manual: `PY S\once-ideal\scripts\once_ideal.py once.csv --sistema 4-3-3 --titulo "Once · Jornada 15" --salida departamento\once_j15` → SVG + PNG.

**`departamento-scouting`** · Listados, DAFO, ranking, trimestral, auditoría anual del proceso, roles.

### 7.6 Datos
**`datos-plataformas`** (subagente `analista-datos`)
```powershell
PY S\datos-plataformas\scripts\normalizar_exportacion.py exportaciones\wyscout.xlsx --competicion "1RFEF G2" --temporada 2026-27
PY S\datos-plataformas\scripts\graficos_scouting.py cuadrantes exportaciones\wyscout_normalizado.csv --x duelos_aereos --y duelos_aereos_ganados_pct --posicion DC --min-minutos 900 --destacar "Nombre"
PY S\datos-plataformas\scripts\graficos_scouting.py ranking exportaciones\wyscout_normalizado.csv --metrica goles_p90 --top 20
PY S\datos-plataformas\scripts\graficos_scouting.py radar exportaciones\wyscout_normalizado.csv --jugadores "A;B" --metricas "goles_p90,xg_p90,tiros_p90"
```
- Técnico: detecta la fuente (Wyscout, FBref, BeSoccer, genérica con `--mapeo`). FBref: `header=1` y `.1` = por 90. Aparta las filas «Promedio». Calcula `*_p90`, `efectividad_tiro`, `goles_menos_xg` y `muestra_suficiente`. El mínimo de minutos sale de `club/parametros.json`.

**`conectores-fuentes`** (nuevo en v0.6)
```powershell
PY -m pip install keyring                                   # claves en el Administrador de credenciales de Windows
PY S\conectores-fuentes\scripts\conectar.py preparar --todas --instalar   # una vez: abre los registros y pide las claves sin mostrarlas
PY S\conectores-fuentes\scripts\conectar.py probar --todas --online       # una petición mínima a cada fuente
PY S\conectores-fuentes\scripts\conectar.py estado                       # sin red: qué hay en caché y qué claves faltan
PY S\conectores-fuentes\scripts\conectar.py plan-liga --liga ES1 --temporada 2024-25 --necesito resultados,eventos,jugadores,elo
PY S\conectores-fuentes\scripts\conectar.py descargar football-data temporada --codigo SP1 --temporada 2024-25 --online
PY S\conectores-fuentes\scripts\conectar.py importar fbref exportaciones\fbref_laterales.csv
PY S\conectores-fuentes\scripts\base_ligas.py sembrar ; PY S\conectores-fuentes\scripts\base_ligas.py resolver ; PY S\conectores-fuentes\scripts\base_ligas.py cargar
PY S\conectores-fuentes\scripts\base_ligas.py consultar cobertura
PY S\conectores-fuentes\scripts\base_ligas.py exportar partidos          # CSV para Power BI
```
- Funcional:
  - El agente trabaja sin conexión.
  - Cuando un informe necesita datos que no están en la caché, pregunta una sola vez a qué fuentes conectarse y cuántas descargas son.
  - Tiene 4 fuentes sin cuenta (StatsBomb, OpenFootball, Football-Data, ClubElo) y 3 con cuenta gratuita, que crea el usuario: API-Football, Kaggle y SoccerNet.
  - Las fuentes que no permiten automatizar (FBref, Transfermarkt, Sofascore…) quedan como consulta y exportación manual.
- Técnico:
  - **Permiso de red:** sin `--online` sale con código 3. Con `--online` pide SI en la terminal, o `--si` si el usuario ya confirmó en el chat. `AGENTE_SIN_RED=1` bloquea todo.
  - **Claves:** se leen del llavero (`keyring`) o de variables de entorno. Nunca se guardan en archivos ni en el manifiesto.
  - **Caché:** `datos/crudo/<fuente>/` no repite descargas. `datos/manifiesto.csv` guarda fecha, URL sin clave, sha256 y licencia.
  - **Cuota y pausas:** cuota diaria de API-Football en `datos/.cuota/` (tope 90 de 100), con paginación automática. Pausa entre peticiones.
  - **Errores:** 401, 403 y 429 paran sin reintentar ni buscar rodeos.
  - **Base de ligas:** `datos/ligas.sqlite` (tablas ligas, codigos, partidos, equipos, elo). Los códigos que apuntan a otro país o género van a revisión.
  - **Muestras sin internet:** `servidor_muestras.py` sirve las muestras para el laboratorio. Cada fuente se redirige con `AGENTE_BASE_URL_<FUENTE>`.
- Análisis de las 28 fuentes: `skills/conectores-fuentes/references/fuentes.md`.

**`integracion-fuentes`** (nuevo en v0.5)
```powershell
PY S\integracion-fuentes\scripts\cruzar_jugadores.py --maestro club\maestro.csv --fuente exportaciones\wyscout.csv --proveedor wyscout --nombre Jugador --equipo Equipo --temporada Temporada --nacimiento Nacimiento --alias-equipos club\equipos_alias.csv --unico --salida integracion\cruce_wyscout
PY S\integracion-fuentes\scripts\unificar_unidades.py exportaciones\gps.csv --conv "Distancia (millas):millas>km" --conv "Vel. max (mph):mph>kmh"
PY S\integracion-fuentes\scripts\unificar_coordenadas.py exportaciones\eventos.csv --proveedor statsbomb --x2 end_x --y2 end_y --dibujo integracion\validacion.png
```
- Funcional: une fuentes que llaman distinto al mismo jugador, miden en unidades distintas o usan otro sistema de coordenadas.
- Técnico:
  - Orden de cruce: decisión humana → ID de proveedor → nacimiento + equipo → nombre parecido dentro del mismo equipo y temporada. El dorsal solo desempata.
  - Umbrales: 90 / 75 (`integracion.*`). `--unico` detecta IDs duplicados.
  - Las decisiones se guardan en `decisiones.csv`.
  - Coordenadas: Opta, Wyscout, StatsBomb, Metrica y tracking centrado, a metros con origen abajo a la izquierda.
- Práctica: `references/laboratorio.md` con los datos de `assets/laboratorio/`.

**`excel-scouting`** · `PY S\excel-scouting\scripts\excel_scouting.py --salida departamento\SCOUTING_2026-27.xlsx --temporada 2026-27 [--jugadores normalizado.csv]`
- Hojas: Base de datos, Control de partidos, Supervisión, Once del mes, Registro de goles, Goles rival y Seguimiento. Fórmulas `COUNTIFS`, listas desplegables y formato condicional.

**`powerbi-scouting`** · `PY S\powerbi-scouting\scripts\modelo_powerbi.py --datos a_normalizado.csv --salida departamento\modelo_pbi [--eventos eventos.csv] [--seguimiento seguimiento.csv]`
- Modelo en estrella + `LEEME_POWERBI.md` con relaciones y DAX. Power BI Desktop solo en Windows.

### 7.7 Vídeo
**`videoanalisis-scouting`** (subagente `analista-video`)
- Codificador: doble clic en `S\videoanalisis-scouting\assets\codificador\CODIFICADOR.html` (Chrome o Edge, sin instalar). Teclas de la botonera, signo Z/X/C, minicampo, marca libre M, modo revisión (Intro acepta, Supr rechaza). Guarda en localStorage y exporta `eventos.csv`.
- Clips: `EXPORTAR_CLIPS.cmd` (doble clic) o `PY S\videoanalisis-scouting\assets\codificador\exportar_clips.py --csv eventos.csv --video partido.mp4 --salida partidos\X\clips`.
- Técnico: ffmpeg con rótulo `drawtext` (textfile, expansion=none). El videoinforme concatena por fase y excluye los eventos rechazados. Test: R3 y R4.

**`observacion-sistematica`** · `PY S\observacion-sistematica\scripts\concordancia.py A.csv B.csv --ventana 3` → acuerdo %, kappa de Cohen, desacuerdos. Kappa ≥ 0,61 para usar los datos.

### 7.8 Informes y calidad
**`informe-scouting-jugador`** (subagente `redactor-informes`)
```powershell
PY S\informe-scouting-jugador\scripts\herramientas_informe.py portada - salida_cover.jpg     # sin retrato
PY S\informe-scouting-jugador\scripts\herramientas_informe.py render informe.html informe.pdf
```
- Estructuras E1–E6 en `references/PROMPT_HTML_INFORMES.md`. Fuentes OFL incluidas.

**`evaluar-informe`** (subagente `evaluador-informes`) · `PY S\evaluar-informe\scripts\validar_informe.py informe.pdf --estructura E1 [--csv eventos.csv] [--json]` + rúbrica de 8 criterios (`references/rubrica.md`).

**`consejo-veredicto`** · Tres voces (escéptico, pragmático, crítico) y síntesis. Sin script.

**`evals-agente`** · `PY S\evals-agente\scripts\regresion.py [--k 3] [--sin-video] [--sin-navegador] [--pdf-referencia informe.pdf]`. Casos de capacidad C1–C17 en `references/casos.md`.

### 7.9 Evolución
**`aprendizaje-scout`** · Correcciones → instintos con confianza → propuesta de regla, que se aplica con `evolucionar-agente`.

**`evolucionar-agente`** (nuevo en v0.5)
```powershell
PY S\evolucionar-agente\scripts\evolucion.py preparar --raiz D:\ScoutingPro --id min600 --titulo "Mínimo 600'" --peticion "no quiero menos de 600 minutos"
# (el agente escribe D:\ScoutingPro\.evolucion\min600\propuesta\club\parametros.json y rellena cambio.json)
PY S\evolucionar-agente\scripts\evolucion.py propuesta --raiz D:\ScoutingPro --id min600
PY S\evolucionar-agente\scripts\evolucion.py aplicar --raiz D:\ScoutingPro --id min600 --confirmacion SI --huella <huella> --pruebas
PY S\evolucionar-agente\scripts\evolucion.py deshacer --raiz D:\ScoutingPro --id min600 --confirmacion SI
```
- Niveles:
  - **1** · parámetro, ficha o botonera: sin código, en `club/`.
  - **2** · reglas, estilo, plantillas, texto de skill: en el clon del repo.
  - **3** · scripts o skill nueva: en el clon, con versión, CHANGELOG y prueba.
- Mapa de qué archivo tocar: `references/mapa_cambios.md`.

**`ingesta-clases`** · `PY S\ingesta-clases\scripts\extraer_pantallas.py clase.mp4 --salida clase1` · `PY S\ingesta-clases\scripts\transcribir.py "D:\curso\grabaciones" --modelo small`.

---

## 8. Subagentes
| Subagente | Hace | Herramientas | Nota técnica |
|---|---|---|---|
| `investigador-jugador` | Dossier con fuentes | Todas | Responde a preguntas acotadas del orquestador (máx. 3 ciclos) |
| `analista-datos` | Por 90, grupos, gráficos | Todas | Usa `datos-plataformas` e `integracion-fuentes` |
| `analista-video` | Codificación, clips, fotogramas | Todas | La IA ve fotogramas, no vídeo continuo |
| `redactor-informes` | Redacta y maqueta | Todas | Corrige solo lo que marca el evaluador |
| `evaluador-informes` | APTO / NO APTO | Read, Grep, Glob, Bash, WebFetch, WebSearch | Sin acceso a la conversación ni a los borradores |

---

## 9. Configuración
`config/parametros.json` (por defecto) ← `club/parametros.json` (tu club, manda) ← variable de entorno `AGENTE_CLUB` (ruta a otra carpeta de club).

| Clave | Por defecto | Lo usan |
|---|---|---|
| `datos.min_minutos_p90` | 450 | normalizar_exportacion.py, rankings |
| `datos.min_minutos_conclusion` | 900 | informes y lecturas |
| `datos.kappa_minimo` | 0,61 | observacion-sistematica |
| `valoracion.escala` / `veredictos` / `potencial` | 1-10 / A-B-C / 1-5 | evaluación, Excel, informes |
| `integracion.umbral_cruce_auto` / `revision` | 90 / 75 | cruzar_jugadores.py |
| `integracion.campo_largo_m` / `ancho_m` | 105 / 68 | unificar_coordenadas.py |
| `proceso.max_iteraciones_evaluador` / `max_ciclos_investigacion` | 3 / 3 | orquestador |
| `juego.sistema_preferido` | 4-3-3 | once-ideal, ficha |
| `conexion.modo` | offline | conectar.py (sin conexión hasta que el usuario lo autoriza) |
| `conexion.pausa_segundos` / `api_football_max_dia` / `max_partidos_eventos` | 1 / 90 / 20 | conectar.py |
| `conexion.fuentes_permitidas` | todas | conectar.py (el club puede limitar a qué fuentes se conecta) |

> **Técnico** · Los scripts leen el parámetro con la función `parametro(seccion, clave, defecto)`. Un argumento en la línea de comandos siempre manda sobre la configuración.

---

## 10. Calidad y pruebas
| Prueba | Protege |
|---|---|
| R1 · R2 | Validador: acepta lo bueno y detecta 6 reglas críticas |
| R3 | Exportador de clips (9 clips, excluye rechazados, videoinforme) |
| R4 | Codificador en navegador (Playwright) |
| R5 | Un informe publicado sigue pasando las reglas (opcional) |
| R6 | Normalizar Wyscout y FBref, cuadrantes, Excel, kappa |
| R7 | Export de equipo con filas «Promedio», efectividad, hoja Supervisión |
| R8 | Laboratorio de integración completo |
| R9 | Evolución: no aplica sin SÍ ni con huella distinta; aplica, registra y deshace |
| R10 | Conectores: no salen a internet sin --online, sin confirmación ni con AGENTE_SIN_RED=1 |
| R11 | Conectores de 5 fuentes contra el servidor de muestras: caché, paginación, cuota, error de plan y clave rechazada; claves fuera del manifiesto |
| R12 | Base de ligas: semilla, código a revisión, carga de 4 fuentes de partidos y Elo, equipos unidos entre fuentes |
| R13 | Contenido metodológico mínimo de las skills y libro de estilo |
| R14 | Extracción diaria: sin permiso no sale; prioridades, lotes de 20, cuota, errores de plan, reanudación, sin duplicados e importación manual a la base |
| R15 | Análisis de equipo: señales frente a la liga, muestra mínima y skills de conocimiento del juego |

> **Técnico** · *pass^k* (todas las repeticiones deben pasar) para regresión; *pass@k* (al menos una de k) para capacidad. Ejecuta la regresión antes y después de cada cambio de nivel 2 o 3.

---

## 11. Seguridad, licencias y límites
- **Datos de pago** (Wyscout, Hudl, InStat, BeSoccer, Sportmonks): solo exportaciones que entrega el usuario con su licencia. No se redistribuyen a terceros (cursos, clientes) sin permiso del proveedor.
- **Web:** no se rodean bloqueos ni se hace scraping de sitios que lo prohíben (FBref, Transfermarkt, Sofascore, FotMob, WhoScored, Understat, WorldFootball, StatBunker, Soccerway, Flashscore). `conectores-fuentes` solo automatiza fuentes abiertas o con API oficial.
- **Claves de API:** en el llavero del sistema o en variables de entorno; nunca en archivos, logs ni en el repositorio. Las cuentas las crea el usuario.
- **Datos abiertos:** StatsBomb Open Data (uso con atribución, condiciones propias), Wyscout Public Dataset (CC BY 4.0), Metrica y SkillCorner (datos de muestra con licencia propia).
- **Vídeo:** solo propio o con derecho de uso; nada de YouTube ni de televisión.
- **Personas:** sin fotos descargadas, sin datos privados, prudencia con menores.
- **Repositorio:** privado y con licencia propietaria (`LICENSE`); terceros en `NOTICE.md`.
- **Límite:** un agente de IA puede equivocarse; una persona revisa antes de decidir o publicar.

---

## 12. Diagnóstico rápido
| Síntoma | Dónde mirar | Arreglo |
|---|---|---|
| El informe sale NO APTO 3 veces | Nota del evaluador | Falta dato clave → ciclo de investigación, o rebajar el alcance del informe |
| Ranking con jugadores de pocos minutos | `muestra_suficiente` en el CSV | Sube `datos.min_minutos_p90` o filtra |
| El mismo jugador aparece dos veces | `integracion/cruce_*/revision.csv` | Decide en `decisiones.csv` y vuelve a ejecutar |
| Tiros dibujados en la portería propia | Dibujo de `unificar_coordenadas.py` | `--invertir-periodo 2` o proveedor equivocado |
| Valores absurdos (10.000 km) | Columna `__orig` | Unidad de origen mal declarada en `--conv` |
| El codificador no guarda | Navegador en modo privado | Usa una ventana normal (localStorage) |
| Clips sin rótulo | ffmpeg sin `drawtext` | Usa el build completo (Gyan.FFmpeg) |
| «Modo sin conexión» al descargar | Es lo esperado | Autoriza y repite con `--online` |
| API-Football «Free plans do not have access to this season» | Plan gratuito | Usa una temporada permitida o football-data |
| «falta la credencial APIFOOTBALL_KEY» | `conectar.py estado` | `conectar.py preparar api-football` |
| Un código de liga en «revisión» | `base_ligas.py consultar ligas` | Corrige el código en `club/ligas_interes.csv` y vuelve a sembrar |
| Un cambio rompió algo | `evolucion/REGISTRO.md` | `evolucion.py deshacer --id … --confirmacion SI` |

---

## 13. Preguntas frecuentes (para responder a terceros)
**¿Es un modelo entrenado propio?** No. Es Claude con instrucciones especializadas (skills), subagentes y herramientas. El valor está en el método, las reglas, las herramientas y la evaluación. Es más barato de mantener que un modelo entrenado y se actualiza editando texto.

**¿Qué hace la IA y qué hacen los scripts?** La IA entiende la petición, investiga, razona, redacta y decide qué herramienta usar. Los scripts hacen lo que tiene que ser exacto y repetible: normalizar, cruzar, convertir, calcular, cortar vídeo y validar.

**¿Cómo se evita que invente?** Con reglas que obligan a dar fuente y corte, separar dato y lectura, y no afirmar lo que el nivel del dato no permite. Además, un validador automático, un evaluador independiente que no ve el borrador y pruebas de regresión.

**¿Funciona sin internet?** Las herramientas, sí: codificador, clips, Excel, gráficos, cruce y validación. Razonar necesita Claude conectado e investigar necesita la web.

**¿Dónde están los datos del club?** En la carpeta de trabajo del usuario. El plugin no los sube a ningún sitio. Claude los lee cuando se le pide un trabajo.

**¿Se puede adaptar a mi club sin programar?** Sí. Pides el cambio con tus palabras. `evolucionar-agente` lo propone con un esquema y las diferencias, y solo lo aplica si dices SÍ. Se puede deshacer.

**¿Cómo se une un dato de Wyscout con uno de StatsBomb y uno de GPS?** Con `integracion-fuentes`: tabla maestra con ID propio, cruce por ID, nacimiento y equipo o nombre dentro del equipo (con revisión humana), unidades y coordenadas comunes, y un dibujo de validación.

**¿Cómo se actualiza?** El autor publica una versión nueva en el repositorio privado y el usuario ejecuta `/plugin marketplace update scouting-pro`. Las personalizaciones de `club/` no se pierden.

**¿Qué relación tiene con ECC?** Se inspira en sus patrones (licencia MIT). No incluye su código. Ver `NOTICE.md`.

---

## 14. Glosario técnico
- **Skill**: carpeta con `SKILL.md` (instrucciones + descripción que decide cuándo se usa), referencias y scripts.
- **Subagente**: especialista con contexto propio y herramientas limitadas.
- **Orquestador**: skill que reparte el trabajo entre subagentes.
- **Generador–evaluador**: uno produce y otro revisa sin ver el proceso, hasta 3 vueltas.
- **pass@k / pass^k**: al menos una de k pasa / todas las k pasan.
- **Contrato de observación**: JSON de salida común de los scripts.
- **Huella**: resumen SHA-256 del cambio propuesto; garantiza que se aplica lo que se enseñó.
- **Modelo homogéneo**: datos de varias fuentes con ID propio, unidades y coordenadas comunes.
- **Granularidad**: agregado, eventing o tracking.
