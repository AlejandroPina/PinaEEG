# Corriente de fallo en los electrodos

**150 kΩ en cada electrodo, REF y BIAS (51 kΩ + 49,9 kΩ + protector + 49,9 kΩ), con alimentación de ±2,5 V.** Son cálculos, no medidas: [`calculos_v081.py`](../hardware/calculos/calculos_v081.py).

## Decisión actual (esquema v0.81)

La tabla actual, con averías ocultas, está en [`respuestas_v081.md`](../hardware/revision/respuestas_v081.md), apartado 3.3. La que sigue es la de la v0.8.

1. **150 kΩ en cada electrodo, en REF y en BIAS, repartidos a ambos lados del protector ESD.** Así ningún conector llega al circuito sin resistencia. La primera es de tamaño 1206 para soportar mejor las descargas. Cálculo con cuerpo de 0 Ω y resistencias al −1 %:

| Avería | Un electrodo | Suma por el cuerpo |
|---|---|---|
| Un protector ESD en corto a masa, con BIAS a ±2,5 V | 11 µA | 11 µA |
| U14 en corto: U3 apaga la parte analógica | 0 tras el corte | 0 |
| ADS1299 averiado en muchas patillas a la vez | 34 µA | 103 µA |
| Lo anterior y además un regulador en corto | 44 µA | 132 µA |
| Lo anterior y además los dos reguladores en corto | **53 µA** | 160 µA |
| Lo anterior, U14 en corto y sin protección (NiMH) | **78 µA** | 234 µA |
| ADS1299 averiado y además un protector en corto | 32 µA (v0.5, sin recalcular) | - |

2. **La cifra que se compara con los 50 µA es la de un electrodo.** IEC 60601-1:2005 mide la corriente auxiliar «entre una conexión al paciente y todas las demás» (8.7.4.8, tabla 3): 10 µA en uso normal y 50 µA con una avería, en continua. Con una avería el cálculo queda dentro. Las combinaciones de tres o más averías superan 50 µA y no se cubren. La suma no es esa medida. Falta contrastarlo con la edición vigente y medirlo; un laboratorio lo confirmaría si se certifica.
   El equipo **está pensado para usarse con personas**. El prototipo no se conecta a nadie hasta pasar las pruebas de banco: resistencias, corriente de cada electrodo en uso normal y con averías, y aislamiento del USB.
3. **Medida de impedancia:** usar solo 6 nA. Hay que bloquear 6 y 24 µA y releer el registro; sin resolver por hardware. El ADS1299 ya no puede medir así el electrodo REF, porque queda detrás de U13.
4. Una fuga de 10 nA en un protector desplazaría la medida hasta 1,5 mV: 101 kΩ más un electrodo de 50 kΩ. Es el máximo de la ficha a ±2,5 V; hay que medirla.
5. **BIAS:** C50 pasa a 100 nF. El modelo da 62° de margen en el uso previsto y 30° en los casos extremos.

Cálculos: [`simple.md`](../hardware/calculos/simulacion/simple.md) y [`referencia.md`](../hardware/calculos/referencia.md). Lo que sigue es el historial de las versiones con 0 y 5 V.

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
| **B+. Usada en la v0.2** | 62 kΩ | 120 kΩ | 29 µA | 44 µA | 43 µA | 0,39 | 51 dB |
| C. 100 kΩ en todos | 100 kΩ | 107 kΩ | 26 µA | 50 µA | 27 µA | 0,49 | 47 dB |
| D. Cumplir 10 µA incluso averiado | 267 kΩ | 536 kΩ | 7 µA | 10 µA | 10 µA | 0,77 | 39 dB |

Descartadas: condensadores en serie (eliminan los potenciales lentos) y limitadores con transistores (demasiada dispersión a 50 µA).

El rechazo empeora porque la referencia común alimenta 8 entradas y cada canal solo una. Se supone la capacidad típica de 20 pF por entrada, sin tolerancia publicada, así que hay que medirlo.

## Decisión anterior (v0.2)

1. **62 kΩ en cada electrodo y en REF, 120 kΩ en BIAS.** F1, F2 y F3 quedan bajo 45 µA en el cálculo, sin contar con el firmware.
2. **Límite de esa cifra:** F3 supone que fallan solo dos patillas. Si el ADC se avería en muchas a la vez, el cálculo da hasta 78 µA por un electrodo y hasta 246 µA en total por el cuerpo. Con 100 kΩ serían 49 y 157 µA. Un laboratorio debe decir qué caso y qué corriente cuentan. **Es uno de los motivos por los que este prototipo no se conecta a personas.**
3. **Medida de impedancia:** un error de firmware podría pedir 24 µA por canal, y con SRB2 las corrientes se suman en REF. Hay que bloquear 6 y 24 µA, y releer el registro. Sin resolver por hardware.
4. Coste: algo más de ruido y unos 20 dB menos de rechazo de red. Hay que medirlo; C41 a C49 permiten equilibrar.
5. Una fuga de 10 nA en un protector ESD desplaza la medida hasta 0,6 mV. Solo importa si varía durante los potenciales lentos.
6. **BIAS:** C50 pasa de 1,5 a 47 nF. En el peor uso previsto con 8 canales, el modelo da 49° a 58° de margen; con 10 nF daba 23° a 29°. A cambio, BIAS ayuda menos a 50 Hz: 13 a 15 dB. Con electrodos de 200 kΩ y cables largos baja a unos 21°. Modelo: [`estabilidad_bias.py`](../hardware/calculos/estabilidad_bias.py).
7. Dos averías a la vez no están cubiertas.

## Decisión anterior (v0.1)

1. **Montar la opción A.** Cubre F1 y F2 sin añadir ruido a la señal.
2. **Reducir el riesgo de F3 con un corte automático:** si el ADC deja de responder o los canales se saturan de forma anómala, el ESP32-S3 apaga la alimentación analógica (`AN_EN`). Reduce la duración del fallo, pero no limita la corriente ni equivale a cumplir la norma.
3. **Mantener la misma placa para A y B.** Solo cambian valores. Si un laboratorio exige cubrir F3, se monta B.
4. **Cambiar los condensadores a masa por uno diferencial** entre INxN e INxP en los 8 canales, como aconseja el datasheet: 470 pF en A y 47 pF en B (corte a 32-34 kHz). Con B, los 1 nF iniciales mezclarían en torno a un 3 % entre canales a 100 Hz.
5. Prever un condensador a masa por canal, sin montar, para equilibrar la referencia tras medir.
6. En el firmware, limitar la corriente de medida de impedancia a 6 nA; el ADS1299 permite hasta 24 µA.

El margen de F2 es mínimo: 49,6 µA. Puede convenir subir BIAS a 120 kΩ tras comprobar su estabilidad.

## Qué hacen otras placas

Leído en sus archivos de diseño el 29-12-2026. Corriente entre dos electrodos, uno a cada extremo de 5,25 V, con cuerpo de 0 Ω y resistencias al −1 %. Es un cálculo nuestro.

| Placa | Resistencia por electrodo | Corriente con avería | Aislamiento del USB |
|---|---|---|---|
| [OpenBCI Cyton](https://github.com/OpenBCI/V3_Hardware_Design_Files) | 2,2 kΩ | 1.205 µA | Sin USB: solo batería y radio |
| [Cerelog ESP-EEG v2](https://github.com/Cerelog-ESP-EEG/ESP-EEG) | 2 kΩ | 1.326 µA | No |
| [HackEEG](https://github.com/starcat-io/hackeeg-shield) | 4,99 kΩ | 531 µA | No comprobado |
| [FreeEEG32 beta](https://github.com/neuroidss/FreeEEG32-beta) | Ninguna en la placa | No calculada: depende de lo que se conecte | Sí, datos y alimentación |
| **PinaEEG v0.81** | **150 kΩ** | **17 µA** (tope por electrodo con el ADS1299 averiado: 31) | Sí en datos; sin conexión de carga |

OpenBCI, Cerelog y PiEEG avisan de que no son productos sanitarios. Su protección principal es la batería sin conexión a la red.

## Precedente

En el [foro de TI](https://e2e.ti.com/support/data-converters-group/data-converters/f/data-converters-forum/934759/ads1299-60601-certification-using-ads1299), otro diseñador con ADS1299 usaba 51 kΩ para quedar bajo 50 µA y advertía de que un laboratorio podría exigir 10 µA, con unos 250 kΩ y mucho más ruido. TI no recomienda valores: remite al laboratorio de ensayo.
