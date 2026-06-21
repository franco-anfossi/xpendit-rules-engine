# Análisis de Gastos — al 2026-06-21

## Desglose por estado
- APROBADO: 5
- PENDIENTE: 20 (6 por anomalía)
- RECHAZADO: 25

## Anomalías detectadas
### Duplicados exactos: 7 grupos
- 50 USD 2026-06-01 → g_001, g_011 (baja confianza)
- 120 USD 2026-05-27 → g_002, g_012 (baja confianza)
- 120 USD 2026-03-13 → g_025, g_029 (baja confianza)
- 70 USD 2026-06-01 → g_036, g_041 (baja confianza)
- 150 USD 2026-03-13 → g_037, g_039, g_047 (baja confianza)
- 130 EUR 2026-04-22 → g_038, g_050 (alta confianza)
- 90 USD 2026-06-06 → g_042, g_043, g_044 (alta confianza)
### Montos negativos: 0

## Filas inválidas descartadas: 0

## Optimización N+1
Las tasas solo dependen de la fecha, así que el cliente real se envuelve en un `CachingRateProvider` (decorador sobre `RateProvider`) que cachea por fecha: una sola llamada real por fecha única, en lugar de una por gasto.

- Naive: 50 llamadas (una por gasto).
- Optimizado: 25 llamadas (una por fecha única).
