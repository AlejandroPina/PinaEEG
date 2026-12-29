# Respuestas a la revisión de la v0.4

## Gemini (29-12-2026): «pasar tras corregir»

Declara que no pudo abrir ninguna ficha. Se ha contrastado cada punto con las fichas:

| Punto | Resultado |
|---|---|
| «Impide fabricar»: EN y MODE de U4 unidos | **No es un fallo.** Son dos entradas digitales; MODE en alto fuerza PWM y no puede quedar al aire (ficha del TPS63802, 9.3.2 y 9.3.3). EN admite señales lentas |
| Bloqueo con `V_ISO` lenta o avería de Q4/Q5 | **Simulado**, ver abajo. Cumple |
| R69 y R70 en el arranque del ESP32-S3 | **No es un fallo.** Las patillas de arranque son GPIO0, 3, 45 y 46; estas son 11 y 12 |
| BIASREF sin conectar | **No es un fallo.** El ADS1299 genera la referencia interna con BIASREF_INT = 1 y admite dejar la patilla libre si no se usa (10.1.1) |
| Regulador en corto rompe el ADS1299 | Ya conocido y aceptado |
| Corrientes por patillas sin alimentar | **Mejora pequeña pendiente:** al apagar, MISO y DRDY del ADS1299 pueden empujar unos milisegundos hacia el ESP32 ya apagado. Propuesta: 220 Ω en serie en las dos |
| Batería | Coincide: pack con conector polarizado, protección y NTC |

### Bloqueo de carga, simulado

Barrido de `V_ISO` de 0 a 5 V con transistores genéricos y batería a 4,2 V (`casos_bloqueo.py`).

| Caso | U4 (todo) apagado desde | U5 (analógica) apagado desde |
|---|---|---|
| 0 °C, ganancia baja | 1,27 V | 1,95 V |
| 25 °C | 1,17 V | 1,58 V |
| 50 °C | 1,06 V | 1,41 V |
| Q4 abierto | no actúa | 1,58 V |
| Q5 abierto | 1,17 V | no actúa |
| Q4 o Q5 en corto | el equipo no enciende, o no mide | igual |

El cargador no empieza hasta 3,2 V, así que el bloqueo siempre actúa antes. Si PS1 o F2 están averiados no llega tensión: ni carga ni bloquea, pero la barrera de PS1 sigue ahí.

## ChatGPT

Pendiente.
