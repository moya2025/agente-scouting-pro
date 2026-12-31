---
name: control-calidad-datos
description: >-
  Puerta obligatoria previa al radar, informes de jugadores y portfolio. Comprueba
  ingestión real, frescura, granularidad, cobertura posicional, identidad y evidencia.
  No usa ninguna IA, no consulta internet por sí sola y no publica informes.
metadata:
  version: "0.1.0"
---

# Control de calidad del dato antes de informar

1. Ejecuta los conectores autorizados (conectores-fuentes), conserva el archivo
   original, licencia, URL, fecha de extracción y SHA-256. No confundas descarga,
   importación, normalización, identidad resuelta y publicación.
2. El catálogo del club define las fuentes obligatorias por liga/temporada y
   granularidad. Una fuente no aplicable exige decisión documentada del scout;
   una fuente prohibida o bloqueada no se sortea. Las APIs usan claves del
   usuario, no claves en el código. Un dataset histórico nunca cuenta como fresco.
3. Ejecuta `scripts/puerta_datos.py --db datos/ligas.sqlite --manifest datos/manifiesto.csv --policy club/cobertura_informes.json`.
   Las políticas admiten una lista de requisitos por fuente, liga, temporada,
   tabla, columnas, mínimo de registros y patrón de archivos. Se requiere
   evidencia hash verificable, frescura de descarga y de la fecha efectiva del dato para cada requisito. Los partidos futuros o sin resultado no acreditan actualidad. Una fuente de
   resultados no satisface una exigencia de métricas de jugador.
4. Si el resultado es BLOQUEADO, no redactes informe definitivo ni radar de
   fichajes. Entrega al operador únicamente las causas y la próxima carga.
   No uses IA externa para rellenar ausencias. Si solo existen datos agregados,
   no infieras conductas técnicas o tácticas observadas.
5. Con el resultado DATOS_APTOS, la identidad y los denominadores siguen sujetos
   a integracion-fuentes y la ficha del club. La puerta no certifica por sí sola el vínculo de cada fila a su fichero ni resuelve identidades. Los perfiles requieren métricas
   por posición y corte; cualquier evidencia táctica debe ser entregada por el
   scout o derivada de material con derecho de uso.
6. Los resultados son entradas para scouting-completo, nunca una aprobación
   editorial. Aplicar evaluar-informe: validador real y rúbrica independiente,
   máximo tres vueltas, después aprobación humana. No guardar en portfolio sin
   aprobación. Registrar versión de política y huella de cada documento.
7. Un proveedor de IA, local o remoto opcional, puede enriquecer la investigación
   con evidencia verificable; no puede saltarse puertas ni modificar la base
   automáticamente. No enviar datos privados a terceros sin permiso explícito.

La puerta funciona offline. Su código de salida 0 significa DATOS_APTOS para
la política concreta; 1 significa BLOQUEADO; 2, configuración inválida.
El alcance debe fijarse antes de ejecutar; no rebajar la política para forzar APTO.
