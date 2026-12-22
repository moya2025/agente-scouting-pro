# Métricas avanzadas: qué miden y qué dato exigen

Definiciones redactadas para el agente. Las fórmulas exactas cambian según el proveedor: cita siempre al proveedor y la definición que use.

| Métrica | Qué mide | Dato que exige | Cuidado |
|---|---|---|---|
| xG | Probabilidad de gol de cada tiro | Eventos de tiro con posición (y, según el modelo, parte del cuerpo y tipo de asistencia) | Un solo modelo por comparación |
| PSxG | Calidad del remate a puerta, una vez colocado | Tiros con la coordenada de portería | Sirve para valorar porteros: PSxG recibido − goles encajados |
| xA / xT / Pass Value | Valor creado por el pase o la conducción | Eventos con origen y destino; una rejilla de amenaza para xT | Depende de la rejilla y del modelo |
| xBU | Participación en jugadas que acaban en tiro, sin contar el último pase ni el remate | Secuencias de posesión con xG | Premia a los jugadores de equipos dominantes |
| Packing | Rivales superados por un pase o una conducción | Posiciones de todos los jugadores (*tracking* o *freeze frames*) | Con solo eventos no se calcula. La variante «recibido» sirve para valorar desmarques |
| PPDA | Pases que el rival completa por cada acción defensiva propia en su zona | Eventos de pase y defensivos con coordenadas | Cuanto más bajo, más presión. Al cuerpo técnico se le explica con palabras |
| Field tilt | % de pases en el último tercio sobre el total de ambos equipos en sus últimos tercios | Eventos de pase con coordenadas | Mide dominio territorial, no posesión |
| Recuperaciones tras presión | Recuperaciones en los 5 segundos siguientes a presionar | Eventos de presión (StatsBomb los tiene) | No todos los proveedores registran la presión |
| Deep completions | Pases completados dentro del área que no son centros | Eventos de pase con coordenadas | Cuidado con muestras pequeñas |
| Altura de la línea defensiva | Altura media de la última línea con posesión rival | *Tracking* o *freeze frames* | Interprétala junto al bloque (alto, medio o bajo) |
| Toques bajo presión | Acciones con un rival encima | Eventos con la marca «bajo presión» | Útil para pivotes y centrales |
| Conducciones progresivas | Conducciones que acercan claramente al área | Eventos de conducción con origen y destino | El umbral cambia según el proveedor |

**Comparar ligas.** Los percentiles de dos ligas distintas no se comparan. Si hace falta, aplica un ajuste de nivel declarado (velocidad de juego, densidad de duelos, presión) y explica que es una estimación.
