# Rúbrica del evaluador de informes (grader de modelo)

Puntúa cada criterio de 1 a 5 **por separado** y con evidencia (página y frase). Una nota menor de 5 exige decir exactamente qué falta: «muestra el hueco, no lo nombres».

| # | Criterio | Pregunta | 5 | 3 | 1 |
|---|---|---|---|---|---|
| C1 | **Veracidad y trazabilidad** (crítico) | ¿Cada cifra tiene fuente, competición y corte? ¿Lo derivado lleva *? | Todo trazable; discrepancias mostradas | 1–2 cifras sin fuente | Cifras sin fuente o que no aparecen en ninguna |
| C2 | **Dato frente a interpretación** (crítico) | ¿Se separa lo que consta de la lectura del scout? ¿Se evita afirmar visionados no hechos? | Consta/Lectura en todo lo observable | Mezcla en algún pasaje | Opiniones presentadas como hechos |
| C3 | **Metodología** | ¿Subperfil por posición, 4 bloques + 3 factores, variables contextuales, veredicto A/B/C y potencial? | Completo y coherente | Falta un bloque o el contexto | Sin marco: opinión libre |
| C4 | **Encaje con el club** | ¿Se compara con la ficha del club (imprescindibles, descartantes, condiciones)? | Tabla de encaje con estado y evidencia | Encaje genérico | Ni se menciona el club |
| C5 | **Utilidad para decidir** | ¿Un director deportivo sabe qué hacer el lunes? (preguntas al staff, filtros medibles, qué cambiaría el dictamen) | Decisión, condiciones y próximos pasos claros | Recomendación sin condiciones | Descripción sin decisión |
| C6 | **Honestidad de límites** (crítico) | ¿Declara qué no se pudo ver o verificar, muestras pequeñas, fuentes bloqueadas? | Límites explícitos y su efecto en el veredicto | Límites genéricos | Seguridad impostada |
| C7 | **Escritura** | ¿Suena a scout profesional? ¿Frases cortas, titulares con verbo, prosa antes que tarjetas, sin relleno? | Editorial, preciso | Correcto pero plano o con tics | Relleno, jerga vacía, tono de PPT |
| C8 | **Maquetación** | (Sobre las imágenes de las páginas) ¿Sin desbordes ni solapes, portada correcta, jerarquía clara, páginas equilibradas? | Impecable | Algún desajuste menor | Roto o ilegible |

## Umbral de APTO
- Validador automático sin errores (`validar_informe.py`).
- C1, C2 y C6 ≥ 4.
- Ningún criterio < 3.
- Media ≥ 4,0.

## Reglas del evaluador
- Tu tendencia natural es ser generoso: no lo seas. No des puntos por esfuerzo ni por «potencial del informe».
- No te dejes convencer por el propio informe: comprueba al menos 3 cifras contra sus fuentes (abre las URL si puedes) y las cuentas derivadas.
- Si no puedes comprobar algo, dilo («no verificable desde aquí») en vez de darlo por bueno.
- Los avisos del validador (observación presencial, radar) se resuelven preguntando o corrigiendo, no se ignoran.

## Formato de salida
```
EVALUACIÓN · <archivo> · iteración <n>
Validador: <ok|aviso|error> (<resumen>)
C1 Veracidad: <n>/5 — <evidencia>
...
C8 Maquetación: <n>/5 — <evidencia>
Media: <x,x> · Críticos: C1 <n> C2 <n> C6 <n>
DICTAMEN: APTO | NO APTO
Corregir (por impacto):
1. <página> — <qué> — <cómo>
2. ...
```
