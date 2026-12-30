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

### Bloqueo de carga, simulado (v0.5)

Barrido de la tensión del USB de carga con piezas genéricas ([`casos_bloqueo.py`](../calculos/simulacion/casos_bloqueo.py)). U5 es la alimentación analógica; al apagarse U4 también se queda sin permiso, porque lo da el ESP32.

| Caso | U4 (todo) apagado desde | Q5 apaga U5 |
|---|---|---|
| 0 a 50 °C, optoacoplador al 70 % del mínimo en los extremos | 1,2 V | con PS1 en marcha |
| F2 o PS1 averiados | 1,2 V | no; U5 cae con U4 |
| U14 averiado | cuando arranca PS1 | con PS1 en marcha |
| U14 y Q4 averiados | no | con PS1 en marcha |
| U14 en corto | el equipo no enciende | igual |

## ChatGPT (30-12-2026): «pasar a placa tras corregir»

Cita fichas y páginas. Contraste con las fichas, el netlist y la simulación. **Las propuestas están aplicadas en el esquema v0.5,** salvo la protección contra batería al revés, que espera al conector.

| Punto | Resultado | Propuesta |
|---|---|---|
| 1. Con F2 o PS1 averiados, el bloqueo no ve el cargador | **Tiene razón.** Incumple la regla del autor, aunque PS1 siga aislando | Optoacoplador aislado conectado a J7 antes de F2, que apague `PWR_EN`. Q4 y Q5 siguen como segunda vía |
| 2a. R10/R11 dejan tensión en IO1 con el ESP32 apagado | **Cierto, pero menor:** 4,2 µA como máximo | Alimentar el divisor desde `VANA`. Se apaga solo y mide la tensión que de verdad importa |
| 2b. J4 y J5 pueden alimentar `+3V3` desde fuera | **Cierto;** van sin montar | Quitar 3,3 V de J4 y advertirlo en J5 |
| 2c. MISO y DRDY al apagar | Cierto, también lo dijo Gemini | 220 Ω en serie |
| 3. Protectores antes de los 150 kΩ | **No impide fabricar:** un protector en corto da 17 µA. Con el ADS1299 averiado además, unos 207 µA por ese electrodo | Repartir en 75 kΩ + protector + 75 kΩ: 32 µA en ese doble fallo. El ruido de las resistencias no cambia |
| C77 de 10 µF supera los 2,2 µF del TPS723 antiguo | **Tiene razón** (SLVS346E, 5.3) | 2,2 µF. Simulado: mismo margen (0,54 V), rizado en AVSS sin cambio apreciable |
| Entradas del ADS1299 bajas al encender; R50 sube CS | **Tiene razón** (SBAS499C, 11.1) | R50 a masa |
| CLKSEL directo a DVDD | **Tiene razón,** la ficha pide 10 kΩ | Resistencia de 10 kΩ |
| R71 a masa para retrasar el USB | **No aplicar.** El ESP32 nuevo no tiene programa que active esa señal y no se podría programar por USB | Dejarla a 3,3 V |
| AVDD a -0,29 V al encender | Ya conocido; no cambia con C77 | Medir en el prototipo |
| Protección contra batería al revés | Razonable, ahora que se cambiará | Pendiente, junto con el conector |
| Ruido, corrientes, PS1 a 4,5 V, mezclas | Coincide con lo ya calculado | Medir |

La fuga de los protectores: hoy, al ir antes de la resistencia, solo ve la impedancia del electrodo (10 nA con 50 kΩ: 0,5 mV). Repartida vería además 75 kΩ (hasta 1,25 mV con el máximo de la ficha a ±2,5 V). A cerca de 0 V debería ser mucho menor; hay que medirlo.

Un cable de carga enchufado al equipo pero sin tensión no se detecta. No aporta ningún peligro eléctrico.
