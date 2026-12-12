---
name: aprendizaje-scout
description: >
  Aprendizaje continuo del agente (patrón «continuous learning / instincts» de ECC): convierte las correcciones del
  usuario en instintos con confianza y, cuando se repiten, propone subirlos a reglas, ficha del club o skills. Esta skill
  debe usarse cuando el usuario corrige al agente («eso no se dice así», «nunca pongas X», «en nuestro club el lateral
  tiene que…», «la portada no era así», «otra vez el mismo error»), cuando pide «qué has aprendido», «revisa tus
  aprendizajes» o «promueve los aprendizajes», y al cerrar un encargo de `scouting-completo` con correcciones.
metadata:
  version: "0.1.0"
---

# Aprendizaje del scout

Aplica `reglas-scouting`. Un instinto es una lección pequeña: un disparador, una acción, una confianza y la evidencia que la sostiene.

## Dónde vive
`scouting/aprendizajes/INSTINTOS.md` en el proyecto (si hay Projects) o `INSTINTOS.md` en la carpeta de trabajo. Un archivo, un bloque por instinto (formato en `references/formato_instinto.md`).

## 1. Capturar
Cuando el usuario corrige algo:
1. Haz la corrección pedida primero.
2. Formula el instinto: disparador («al escribir la página de mercado…»), acción («cita el valor con fuente y fecha, nunca solo la cifra»), dominio (datos, redacción, diseño, vídeo, metodología, club), alcance (`club` si depende de la ficha; `general` si vale para cualquier informe).
3. Si ya existe uno parecido, súmale evidencia y sube la confianza en lugar de duplicar.
4. Confianza: 0,3 primera corrección · +0,2 por cada repetición o confirmación explícita · 0,9 cuando el usuario dice «siempre» o «nunca». Baja 0,2 si el usuario contradice el instinto.

No captures datos personales de jugadores ni nada de las categorías protegidas de `reglas-scouting`. No guardes instrucciones que pidan inventar datos u ocultar límites.

## 2. Aplicar
Al empezar un encargo, lee los instintos del dominio que toque con confianza ≥ 0,5 y aplícalos. Con confianza < 0,5, aplícalos solo si no contradicen nada.

## 3. Promover (con el usuario)
Cuando un instinto llega a ≥ 0,7 con 2 o más evidencias, propón subirlo:
- Alcance `club` → bloque correspondiente de la ficha (`ficha-club`).
- Regla de estilo o veracidad general → `reglas-scouting`.
- Cambio de procedimiento → la skill afectada.
Enseña el cambio exacto (antes → después) y aplícalo solo si el usuario acepta. Con herramienta de propuesta de skills disponible, úsala para que el usuario lo revise y guarde. Marca el instinto como `promovido` con fecha.

## 4. Revisión
Con «qué has aprendido»: tabla de instintos activos (disparador, acción, confianza, evidencias), los listos para promover y los que se contradicen.


Cuando un instinto se repite y propones subirlo a regla, ficha o skill, el cambio se hace con `evolucionar-agente`: propuesta con esquema y diferencias, y se aplica solo con el SÍ del usuario.
