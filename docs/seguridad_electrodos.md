# Corriente de fallo en los electrodos

**Opción B aplicada en la v0.2, con 62 kΩ por electrodo y 120 kΩ en BIAS.** La v0.1 usaba la opción A. El corte automático depende del firmware, que aún no existe. Son cálculos, no medidas: [`proteccion_electrodos.py`](../hardware/calculos/proteccion_electrodos.py).

## Objetivo

Que ninguna avería simple haga pasar más de **50 µA** en continua por la persona. Es el límite de primer fallo que se atribuye a IEC 60601-1; hay que confirmarlo en la norma, que es de pago. En uso normal el límite atribuido es de 10 µA.

La corriente entra por un electrodo y sale por otro, así que siempre atraviesa dos resistencias.

## Averías consideradas

- **F1:** una entrada del ADC queda a 5 V. La corriente vuelve por BIAS.
- **F2:** un protector ESD queda en corto a masa. BIAS sube hasta 5 V intentando compensarlo, y su resistencia es la única que limita.
- **F3:** el ADC se avería por dentro y deja un electrodo a 5 V y otro a 0 V.

## Opciones

Ruido en µVrms de 0 a 65 Hz, con ADC y las dos resistencias. El rechazo de red es a 50 Hz, sin equilibrar capacidades ni contar la ayuda de BIAS.

| Opción | Electrodos y REF | BIAS | F1 | F2 | F3 | Ruido | Rechazo |
|---|---|---|---|---|---|---|---|
| Diseño inicial | 4,99 kΩ | 10 kΩ | 354 µA | 530 µA | 531 µA | 0,17 | 73 dB |
| **A. Resistencia en BIAS** | 4,99 kΩ | 107 kΩ | 47 µA | 50 µA | **531 µA** | 0,17 | 73 dB |
| B. Repartida | 53,6 kΩ | 107 kΩ | 33 µA | 50 µA | 49 µA | 0,37 | 53 dB |
| **B+. Aplicada en v0.2** | 62 kΩ | 120 kΩ | 29 µA | 44 µA | 43 µA | 0,39 | 51 dB |
| C. 100 kΩ en todos | 100 kΩ | 107 kΩ | 26 µA | 50 µA | 27 µA | 0,49 | 47 dB |
| D. Cumplir 10 µA incluso averiado | 267 kΩ | 536 kΩ | 7 µA | 10 µA | 10 µA | 0,77 | 39 dB |

Descartadas: condensadores en serie (eliminan los potenciales lentos) y limitadores con transistores (demasiada dispersión a 50 µA).

El rechazo empeora porque la referencia común alimenta 8 entradas y cada canal solo una. Se supone la capacidad típica de 20 pF por entrada, sin tolerancia publicada, así que hay que medirlo.

## Decisión actual (v0.2)

1. **62 kΩ en cada electrodo y en REF, 120 kΩ en BIAS.** Las tres averías quedan bajo 45 µA en el cálculo, sin depender del firmware.
2. Coste: algo más de ruido y unos 20 dB menos de rechazo de red. Hay que medirlo; los condensadores C41 a C49 permiten equilibrar.
3. Una fuga de 10 nA en un protector ESD desplaza la medida hasta 0,6 mV. Solo importa si varía durante los potenciales lentos.
4. **BIAS:** C50 pasa de 1,5 a 10 nF. Con 1,5 nF y 8 canales, el modelo daba solo 5° a 10° de margen de fase; con 10 nF, unos 57°. Con electrodos de 200 kΩ y cables de 1 nF puede seguir oscilando. Modelo: [`estabilidad_bias.py`](../hardware/calculos/estabilidad_bias.py).
5. Dos averías a la vez, como un protector en corto y el chip averiado, no están cubiertas.

## Decisión anterior (v0.1)

1. **Montar la opción A.** Cubre F1 y F2 sin añadir ruido a la señal.
2. **Reducir el riesgo de F3 con un corte automático:** si el ADC deja de responder o los canales se saturan de forma anómala, el ESP32-S3 apaga la alimentación analógica (`AN_EN`). Reduce la duración del fallo, pero no limita la corriente ni equivale a cumplir la norma.
3. **Mantener la misma placa para A y B.** Solo cambian valores. Si un laboratorio exige cubrir F3, se monta B.
4. **Cambiar los condensadores a masa por uno diferencial** entre INxN e INxP en los 8 canales, como aconseja el datasheet: 470 pF en A y 47 pF en B (corte a 32-34 kHz). Con B, los 1 nF iniciales mezclarían en torno a un 3 % entre canales a 100 Hz.
5. Prever un condensador a masa por canal, sin montar, para equilibrar la referencia tras medir.
6. En el firmware, limitar la corriente de medida de impedancia a 6 nA; el ADS1299 permite hasta 24 µA.

El margen de F2 es mínimo: 49,6 µA. Puede convenir subir BIAS a 120 kΩ tras comprobar su estabilidad.

## Precedente

En el [foro de TI](https://e2e.ti.com/support/data-converters-group/data-converters/f/data-converters-forum/934759/ads1299-60601-certification-using-ads1299), otro diseñador con ADS1299 usaba 51 kΩ para quedar bajo 50 µA y advertía de que un laboratorio podría exigir 10 µA, con unos 250 kΩ y mucho más ruido. TI no recomienda valores: remite al laboratorio de ensayo.
