# Las tres bases del dato antes de usar IA

1. **Definición de las métricas.** Qué cuenta cada columna y sobre qué población. Por 90 siempre con mínimo de minutos (en el agente, 450 de suelo y 900 o más para concluir). Los filtros los eliges tú. Mismo nombre de métrica en dos proveedores no implica misma definición.
2. **Granularidad.**
   - **Agregado** (totales por jugador y temporada): rankings, perfiles, filtros.
   - **Eventing** (cada acción con balón, minuto y x/y): mapas, xG, cadenas, zonas.
   - **Tracking** (todos los jugadores y el balón varias veces por segundo): presión, compactación, carreras sin balón, velocidad.
   Una afirmación que el nivel de dato disponible no permite (p. ej. «presiona bien» con datos agregados) no se hace o se marca como lectura de vídeo.
3. **Preparación y limpieza.** Modelo homogéneo: ID propio, unidades canónicas, coordenadas comunes, definiciones documentadas. Es lo que hace que todo cuadre y donde más se equivoca una IA sin supervisión.

El criterio (qué preguntar, qué filtro tiene sentido, si un número es creíble) no lo da ninguna herramienta.
