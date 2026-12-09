---
name: observacion-sistematica
description: >
  Metodología observacional para vídeo: diseñar el instrumento (criterios y categorías con definición observable),
  registrar, analizar y medir la concordancia entre observadores. Esta skill debe usarse cuando el usuario pide
  «crea un instrumento de observación», «criterios y categorías», «como LincePlus», «qué tan fiable es lo que
  codificamos», «comparar mi codificación con la de otro scout», «kappa», o diseña la botonera del codificador para un
  estudio o un modelo de juego.
metadata:
  version: "0.4.0"
---

# Observación sistemática

Aplica `reglas-scouting`. Base: metodología observacional aplicada al deporte (herramientas como LincePlus).

## 1. Instrumento
- **Criterios** (dimensiones) y **categorías** dentro de cada uno, exhaustivas y mutuamente excluyentes. Ejemplos: «Inicio» {corto, largo}; «Transición tras pérdida» {presión inmediata, repliegue, falta táctica}; «Carril» {izquierdo, central, derecho}; «Resultado» {+, =, −}.
- Cada categoría con **definición observable** (qué se ve en imagen) y ejemplo de minuto.
- **Código** corto por categoría (p. ej. JCI/JCE para juego combinativo interior/exterior; TRL/TRC para transición larga/corta). Un criterio sin categorías es un «criterio fijo».
- Traducción al codificador: una línea `tecla;criterio;CATEGORÍA` por categoría (botonera) y la **marca libre** (M) para lo no previsto.

## 2. Registro
- Prueba piloto en 1 partido; ajusta definiciones donde dudes.
- Registro completo con el codificador; contexto en cada evento.
- Registra **cuando la acción ha terminado** (p. ej. al acabar la jugada del gol), no a mitad: así no cambias la categoría a posteriori.
- Si el vídeo es muy largo, corta antes las escenas que se van a observar y registra solo sobre ellas.
- Guarda y comparte el **instrumento** (criterios, categorías, códigos y definiciones) junto con los datos: sin él, los datos no se pueden reutilizar ni comparar. LincePlus exporta ambos y es compatible con software de vídeo (p. ej. Nacsport).

## 3. Fiabilidad
- Dos observadores codifican el mismo tramo (o el mismo observador dos veces separadas por días).
- `python scripts/concordancia.py A.csv B.csv --ventana 3` → acuerdo %, kappa de Cohen y desacuerdos frecuentes. Kappa ≥ 0,61 para usar los datos; si no, se revisan definiciones de las categorías en desacuerdo.

## 4. Análisis
Frecuencias por criterio, % por categoría, secuencias (qué viene después de una pérdida), evolución temporal por tramos de 15', y comparación entre partidos o contextos. Exporta a Excel o Power BI.
