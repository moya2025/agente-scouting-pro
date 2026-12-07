# Formato de instinto

```yaml
---
id: valor-mercado-con-fuente
disparador: "al escribir valor de mercado o coste de un jugador"
accion: "cita la fuente y la fecha del valor; si hay dos fuentes, muestra ambas"
dominio: datos            # datos | redaccion | diseno | video | metodologia | club
alcance: general          # general | club
club: ""                  # nombre si alcance = club
confianza: 0.5
estado: activo            # activo | promovido | descartado
creado: 2026-12-07
---
## Evidencia
- 2026-12-07 · informe Salaverri · el usuario corrigió «valor 2 M€» sin fuente
- 2026-12-09 · informe X · misma corrección
```

Ejemplos de instintos útiles para un agente de scouting:
- «Al describir un partido visto solo en resumen → decir "en el resumen" y no valorar acciones sin balón.»
- «Al usar notas de webs (ratings) → mostrarlas como referencia externa, nunca como valoración propia.»
- «En el CD Atlántico, lateral → el imprescindible es temporizar; un lateral muy ofensivo que no temporiza baja a C.» (alcance club)
- «Portadas → apellido en SVG con degradado; nunca `background-clip:text`.» (diseño)
