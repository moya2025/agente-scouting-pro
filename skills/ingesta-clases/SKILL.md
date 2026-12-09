---
name: ingesta-clases
description: >
  Convierte material formativo (vídeos de clase, diapositivas, transcripciones) en conocimiento del agente: extrae
  pantallas, transcribe, clasifica por herramienta, caso de uso y concepto, escribe apuntes y preguntas de examen y
  decide qué regla, skill o plantilla actualizar. Esta skill debe usarse cuando el usuario pasa vídeos o PDF de un curso
  y dice «extrae lo importante», «resume la clase», «apuntes para el examen», «actualiza el agente con esto».
metadata:
  version: "0.4.0"
---

# Ingesta de clases

Aplica `reglas-scouting`. Se extraen ideas, funciones y lógica; no se reproducen diapositivas ni material de terceros en productos que se vendan.

## 1. Capturar
- Pantallas: `python scripts/extraer_pantallas.py CLASE.mp4 --salida clase1` → pantallas distintas + hojas de contacto con marca de tiempo (sin GPU).
- Audio: si este entorno no puede transcribir, el usuario ejecuta en su PC `TRANSCRIBIR.cmd` (o `python scripts/transcribir.py carpeta --modelo small`) y sube los `.txt`.
- Problemas habituales en Windows al transcribir (resueltos en el script):
  - `py` apunta a un Python roto o ajeno (p. ej. el de un runner de CI): crea un entorno propio con un Python sano (`python -m venv whisper-env`) y usa `whisper-env\Scripts\python.exe`.
  - «Una directiva de Control de aplicaciones bloqueó este archivo» al importar `av`: el script decodifica con ffmpeg (`python -m pip install imageio-ffmpeg`). No hay que desactivar la protección.
  - PowerShell como administrador no deja usar `winget` en paquetes de usuario: usa la vía de `pip`.
- **Audio y pantallas se cruzan**: lo que se dice (criterios, umbrales, opiniones del docente, avisos) suele valer más para el examen que lo que se ve. No cierres los apuntes de una clase solo con capturas.
- Mira las hojas una por una; amplía (recorta) las diapositivas con texto pequeño.

## 2. Ficha de extracción por clase
Módulo · título · docente · herramienta · funciones vistas (menús, filtros, exportaciones) · casos de uso · conceptos y autores citados · métricas definidas · flujo de trabajo · **para el examen** · ideas para el agente.

## 3. Clasificar y decidir destino
| Hallazgo | Destino |
|---|---|
| Función o ruta de exportación de una plataforma | `datos-plataformas/references/plataformas.md` |
| Criterio de valoración, fase o proceso | `reglas-scouting/references/metodologia.md` o la skill de la fase |
| Formato de informe | Estructura nueva en el prompt maestro de informes |
| Comportamiento observable | Botonera de la ficha del club / instrumento de `observacion-sistematica` |
| Comprobación repetible | Caso de `evals-agente` |

## 4. Entregables
Apuntes por clase (documento), test de práctica, lista de cambios propuestos al agente (antes → después) y, si el usuario acepta, los cambios aplicados con su caso de evaluación y versión nueva.
