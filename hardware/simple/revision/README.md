# Revisión de PinaEEG Simple: modelos reproducibles

Cálculos del revisor. No modifican el esquema. Python 3 y numpy, sin modelos de fabricante.

| Fichero | Qué hace |
|---|---|
| `corte.py`, `casos_ronda1.py` | Esquema del commit 24b5e85 y primera corrección propuesta. `python casos_ronda1.py vuelo` y también `act`, `prop`, `arr`, `mant`, `barr`, `barrp`. |
| `corte_propuesto.py`, `casos_propuesto.py` | Segunda propuesta, 400 sorteos por caso. `python casos_propuesto.py arranque` y también `rapidas`, `recarga`, `retenido`, `radio`, `fallos`, `fallos2`, `pilas`. |
| `entradas_bias.py` | Rechazo a 50 Hz, lazo BIAS y ruido con los trece electrodos. Sin argumentos. |
| `resultados_ronda2.txt` | Salida de la segunda propuesta. |

Límites: retardos típicos, salidas de 50 Ω, convertidores y pilas simplificados, U3 averiado con 0,05–2,5 A y tope de 12 V. `radio` y `pilas` se ejecutaron con START de 249 kΩ, 100 nF y 2,2 MΩ; el botón no se usa en ellos. Los tiempos y picos son orientativos. Nada de esto acredita seguridad.
