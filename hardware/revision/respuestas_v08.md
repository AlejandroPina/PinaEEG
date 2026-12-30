# PinaEEG v0.8: respuesta a los 12 puntos

30-12-2026. La v0.8 une las dos propuestas v0.7. **No está autorizada para fabricar.** Nada se ha medido: todo son cálculos, fichas y simulaciones con modelos propios.

**Qué mirar:** [esquema en PDF](../salidas/PinaEEG_esquema.pdf), [conexiones](../salidas/PinaEEG.net), [materiales](../salidas/BOM.csv), [cálculos](../calculos/calculos_v08.py) y [simulaciones](../calculos/simulacion/).

## Resumen

| Punto | Resultado |
|---|---|
| 1. Referencia del ADS1299 | Tenía razón ChatGPT: mi modelo la encendía antes de tiempo. Corregido; la secuencia sigue bien |
| 2. Desacoplos simultáneos | Repetido. AVSS no pasa de 0,00 V en ningún arranque |
| 3 y 4. Margen de U12 y tensión previa | Elegidos **3,85 V** |
| 5. Q8 averiado | R78 pasa a 1 W, tamaño 2512 |
| 6. AO3407A y D12 | Aceptados para prototipo, con una condición de uso. Falta banco |
| 7. Pilas agotadas | Corte con enclavamiento a 4,22 V (4,13 a 4,30) |
| 8. Interruptor físico | SS-12D10L5, en serie con las pilas |
| 9. C51 y C56 | C56 no servía con seguridad: cambiado. C51 se estaba descatalogando: cambiado |
| 10. Aviso de fallo | El ESP32 mide las tres tensiones y corta |
| 11. Corriente en electrodos | Recalculada. Descubierta y corregida una avería nueva: U14 en corto |
| 12. `PinaEEG.net` | Incluido. Error mío: `.gitignore` lo excluía |

**Errores míos que reconozco:** la referencia encendida en el arranque, citar un archivo que no estaba en el repositorio y no haber avisado de que `g_re15` no recuperaba, aunque mi propia salida ya lo mostraba.

## 1 y 2. Arranque

La ficha del ADS1299 confirma `PD_REFBUF = 0` tras el reinicio. Ahora VREFP queda suelta al arrancar, con su condensador a AVSS, y se enciende después por programa. Condensadores entre AVDD y AVSS **y** de cada uno a masa. AVSS puede subir como máximo a +0,2 V.

| Corriente interna supuesta | 3,3 µF entre raíles | 3,3 µF a masa | Ambos | Ambos, 6,6 µF |
|---|---|---|---|---|
| 0 mA | 0,00 V | 0,00 V | 0,00 V | 0,00 V |
| 10 mA | 0,00 V | 0,00 V | 0,00 V | 0,00 V |
| 25 mA | 0,00 V | 0,00 V | 0,00 V | 0,00 V |

También correctos: tolerancias de Q7, Q8 y condensadores; apagado, retirada de pilas y reencendido a 1, 3, 5, 8, 15 y 50 ms. Sin Q7 no arranca, así que sigue siendo necesario. Son 53 casos en `casos_v08.py`, incluidas 13 averías provocadas. Con el inversor en corto entre entrada y salida, AVSS llega a +0,35 V y puede dañar el ADS1299.

**Límite:** la corriente interna del ADS1299 durante el arranque no está publicada. Hay que medir AVSS con osciloscopio.

## 3 y 4. Margen de U12 y tensión previa

Margen = AVSS menos la entrada de U12. «Peor»: inversor a mitad de frecuencia, doble de resistencia y 25 mA. El régimen incluye encender la referencia.

| VSYS | Nominal, régimen | Peor, arranque | Peor, régimen | DVDD si U7 falla en corto |
|---|---|---|---|---|
| 3,72 V | 0,92 V | 0,050 V | **0,135 V** | unos 3,7 V |
| **3,85 V** | 1,05 V | 0,056 a 0,068 V | **0,335 V** | 3,84 V |
| 3,95 V | 1,15 V | 0,162 a 0,243 V | 0,443 V | unos 3,94 V: **supera los 3,9 V máximos** |

- Los 49 mV de ChatGPT se confirman. Durante el arranque solo retrasan la llegada a −2,5 V; no dañan nada.
- U12 necesita como máximo 0,5 V a 200 mA en su versión antigua (0,245 V en la nueva). En proporción, a 25 mA son unos 60 mV.
- **3,85 V** deja margen y mantiene DVDD por debajo de 3,9 V en el caso nominal. Con tolerancias VSYS llega a 3,96 V: ahí se pasaría por 0,06 V, solo con U7 averiado.
- Con las pilas en el corte más bajo (4,13 V), U14 aún puede dar 3,97 V.

**Ruido del TPS7A24:** 300 µVrms a 1,24 V, que a 3,85 V serían unos 930 µVrms entre 10 Hz y 100 kHz. Después está el TPS723, con 65 dB de rechazo a 1 kHz: quedarían unos 0,5 µVrms, muy por debajo de los 60 µVrms propios del TPS723. No decide la tensión. Se añade C98 (10 nF). El rechazo baja con poco margen y a alta frecuencia: medirlo.

## 5. Q8 abierto

Reproduzco los 136 mW. Con Q7 en corto salen 185 mW. Una cota más pesimista da 0,51 W, y U6 totalmente en corto, 1,6 W. R78 es ahora de **1 W** (2512): aguanta sin límite los tres primeros casos. El último depende del corte del ESP32.

## 6. Pilas al revés: AO3407A y D12

Datos de la [ficha AOS rev. 5.1](https://www.aosmd.com/pdfs/datasheet/AO3407A.pdf): 30 V, 25 A en pulso, curva de 10 µs hasta unos 18 V. **AOS no publica en ella energía de avalancha, y no he encontrado modelo SPICE.** El modelo es mío, ajustado a esos datos.

| VBAT al invertir | R total | Pico | Tiempo por encima de 25 A | Tensión en Q6 | Energía en Q6 |
|---|---|---|---|---|---|
| 6,6 V (cambio instantáneo) | 0,25 Ω | **36 A** | 1,2 µs | 21 V | 0,68 mJ |
| 4,2 V (recién cortado) | 0,1 Ω | 24 A | 0 | 20 V | 0,47 mJ |
| 4,2 V | 0,25 Ω | 21 A | 0 | 18 V | 0,42 mJ |
| 1,3 V o menos | cualquiera | < 1 A | 0 | 14 V | ≈ 0 |

- VBAT nunca queda negativa. D12 mantiene Q6 por debajo de 23 V, con límite de 30 V.
- El pico solo existe si VBAT sigue cargada. Con el interruptor apagado, R107 la descarga en unos milisegundos y las pilas están desconectadas. **Norma de uso: apagar antes de cambiar las pilas.**
- El único caso fuera de ficha es invertir las cuatro pilas al instante y con el equipo encendido. Cerrar el circuito exige colocar las cuatro.
- **Banco obligatorio:** invertir con fuente y con pilas, encendido y apagado, midiendo corriente, BAT_F y VBAT.

## 7 y 8. Pilas agotadas e interruptor

- **Corte:** U3 apaga U4 y U14 a 4,22 V, unos 1,05 V por pila. Al hacerlo, R7 baja su propia entrada: haría falta pasar de 9 V para rearrancar. **No vuelve a encender aunque las pilas se recuperen**, hasta mover el interruptor o cambiar las pilas.
- **Arranque:** C97 da un impulso solo al conectar. D14 impide que la recuperación de las pilas lo imite.
- Simulado: 21 casos, con pilas de 4,3 a 7,2 V, rebotes, tolerancias, picos de radio y recuperación brusca. Un solo apagado en todos los agotamientos.
- **Consumo ya cortado:** unos 0,12 mA como máximo. Con el interruptor apagado, solo la fuga de D12.
- **Interruptor:** corta toda la corriente. Su plano indica 3 A a 125 V **en alterna; no da valor en continua**. Consumo previsto: unos 0,12 A de media. Hay que pedir el dato al fabricante o probarlo.
- El corte mira la suma de las cuatro: no detecta una sola pila agotada. Usar juegos iguales.

**Objeción:** no pongo el aviso BAT_LOW por comparador. El ESP32 ya mide las pilas y puede avisar a 4,5 V; así el segundo canal de U3 queda para la protección del punto 11.

## 9. Condensadores

Leído de las curvas de Murata a 25 °C:

| Pieza | Antes | Ahora | Capacidad real |
|---|---|---|---|
| C56 (la ficha pide al menos 10 µF) | 10 µF 0805 | [GRM32ER71E226KE15](https://pim.murata.com/en-us/pim/details/?partNum=GRM32ER71E226KE15%23), 22 µF | 19 µF a 4,5 V; 17 con tolerancia |
| C51 (la ficha pide 100 µF) | GRM32ER60J107ME20, marcado «NRND» | [GRM31CR60J107MEA8](https://pim.murata.com/en-us/pim/details/?partNum=GRM31CR60J107MEA8%23) | 90 µF a 1,2 V; 72 con tolerancia |
| C15 y C16 (U4 pide 15 µF) | 2 × 22 µF 0805 | 2 × GRM32ER71E226KE15 | 41 µF a 3,3 V; 37 con tolerancia |

C51 cumple el valor nominal, no el real. El efecto esperado es más ruido a baja frecuencia: medirlo.

## 10. Fallo de arranque

El ESP32 mide +2,5, −2,5 y 3,0 V por IO5, IO6 e IO7. Si a los 100 ms no están bien, baja `AN_EN` y avisa. **No añado un temporizador por hardware:** si el ESP32 se bloquea, R78 aguanta la avería y las resistencias de electrodo siguen actuando.

## 11. Corriente en los electrodos

Continua por un electrodo, con cuerpo de 0 Ω y resistencias al −1 %. Referencia: 50 µA con una avería.

| Averías | Un electrodo | Suma por el cuerpo |
|---|---|---|
| Un protector en corto a masa | 11 µA | |
| ADS1299 roto en muchas patillas | 34 µA | 103 µA |
| Lo anterior y un regulador en corto | 44 µA | 132 µA |
| Lo anterior y los dos reguladores | **53 µA** | 160 µA |
| Lo anterior, U14 en corto y sin protección (NiMH) | **78 µA** | 234 µA |

**Avería que ninguno había señalado:** si el regulador previo falla en corto (U14 en la propuesta de ChatGPT, U15 en la mía), las pilas llegan directas a la parte analógica, que admite 5,5 V. Ahora:

- U5 es un TPS22810, que soporta 18 V, con las mismas patillas que el anterior.
- El canal B de U3 lo apaga si VSYS pasa de 4,24 a 4,53 V, aunque el ESP32 no quiera.
- Simulado con NiMH a 5,8 V: VANA llega a 5,5 V unos microsegundos. Con pilas de 6,6 V, hasta 6,2 V, así que con alcalinas nuevas la parte analógica podría dañarse.

El caso de una avería cumple el cálculo. Los de tres o más averías superan 50 µA y no se cubren. Falta medirlo y contrastarlo con la norma vigente.

## Otros cambios

- **U4 a 800 kHz, no a 500.** El ADS1299 muestrea a 1,024 MHz. Con 500 kHz ± 10 %, el segundo armónico cae entre 0,9 y 1,1 MHz y podría colarse en la señal. A 800 kHz el primero que coincide es el cuarto, con 3,072 MHz. El valor de R14 (25,5 kΩ) sale de interpolar dos puntos de la ficha: medir la frecuencia.
- Masa única, sin NT1. Lectura del ADS1299 con U15. J5 ya no saca 3,3 V.

## Comprobaciones

- ERC de KiCad: 0 errores y 0 avisos. Solo U2 cruza el aislamiento.
- El verificador detecta los 36 fallos que provoqué a propósito. Las diferencias con la v0.7 son las previstas.
- Las 167 redes con nombre están en `PinaEEG.net`. La placa sigue en la v0.2, y el script de fabricación se niega a usarla.

## Lo que solo dirá el banco

1. Arranque real de AVSS y corriente interna del ADS1299.
2. Inversión de pilas y avería de U14 en corto.
3. Ruido con todo encendido: U4, inversor y radio.
4. Consumo. Las 14 h calculadas con 2000 mAh parten de consumos supuestos.
5. Corriente de fallo y aislamiento. **Primer prototipo sin personas.**

## Preguntas para el revisor

1. ¿Ves alguna forma de que el corte no arranque o rearranque solo? Las piezas son U3, R4 a R7, C96, C97, D13, D14, R112 y R113.
2. ¿Es correcta la protección de VSYS con U3 y U5, y suficiente su rapidez?
3. ¿Hay algún error de patillas en U3, U4, U5, U14 o U15? Los símbolos son propios, hechos desde las fichas.
4. ¿Algo impide pasar a la placa, sabiendo que las medidas de banco quedan pendientes?
