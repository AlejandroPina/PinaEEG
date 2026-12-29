# Propuesta vigente: ±2,5 V sin corte automático

**Estado: propuesta simulada con un modelo propio. No está en el esquema ni en la placa, y nada se ha medido.** Sustituye a [proteccion.md](proteccion.md), que se descarta por complejidad.

**Criterio:** a la persona la protegen las resistencias de los electrodos, que actúan siempre. Si falla un regulador, el ADS1299 puede estropearse.

## Circuito

```text
VSYS -- TPS22918 (AN_EN, CT 1 nF) -- VANA --+-- 4,7 ohm -- LM2664 (SD unido a su V+) -- 4,7 ohm -- TPS72325 --> -2,5 V (AVSS, 30 uF)
                                            +-- 10 ohm --- TPS73225 --> +2,5 V (AVDD, 15 uF)
                                            +------------- TPS7A2030 --> 3,0 V (DVDD y U10)
```

- **Orden de encendido:** −2,5 V, luego +2,5 V y por último 3,0 V.
- **Permiso del +2,5 V:** NPN con emisor en AVSS y base en un divisor 100k / 56k entre masa y AVSS: conduce hacia −1,8 V. Activa un PNP desde VANA, y un divisor 10k / 27k lleva la señal al EN del TPS73225. Simulado de 0 a 50 °C con la versión anterior (PNP desde `AN_EN`) y transistores genéricos: actúa entre −1,2 y −1,85 V.
- **Permiso del 3,0 V:** EN del TPS7A2030 desde el +2,5 V con divisor 10k / 10k.
- **Descarga:** 2,2 kΩ en cada tensión. AVSS lleva el doble de condensador que AVDD para que, al apagar, no suba por encima de masa.
- **Interruptor TPS22918:** apaga todo y evita que `AN_EN` supere la tensión de entrada del LM2664 al perder la batería (su pin SD no admite más de V+ + 0,3 V). Descarga QOD con 220 Ω.
- **Pines NR** de TPS72325 y TPS73225: 10 nF a masa, para reducir su ruido.
- **Diodos:** Schottky de AVSS a masa y el de corriente inversa que muestra TI en la figura 7-1 del TPS723.
- **Electrodos, REF y BIAS:** 150 kΩ (ahora 62, 62 y 120 kΩ).
- Condensadores en valor efectivo.

## Funcionamiento normal

Consumo supuesto de 10 mA en ±2,5 V, más las descargas. «Peor inversor»: 40 kHz y resistencias cercanas al máximo de la ficha.

| Caso | Margen −2,5 V | Margen +2,5 V | AVDD − AVSS |
|---|---|---|---|
| 3,15 V, peor inversor y salto de 10 mA | 0,28 V | 0,53 V | 5,00 V |
| 3,3 V, peor inversor y salto de 10 mA | 0,43 V | 0,68 V | 5,00 V |
| 3,7 V | 0,99 V | 1,08 V | 5,00 V |
| 4,4 V | 1,69 V | 1,78 V | 5,00 V |

- El TPS723 garantiza su precisión con 0,5 V. Por debajo de unos 3,4 V no está garantizada en el peor caso: conviene avisar o parar la medida a esa tensión de batería.
- Pico de entrada al encender: unos 0,25-0,29 A.
- Listo en unos 5-5,5 ms con arranques supuestos de los reguladores; TI da hasta 8 ms típicos para el TPS723.
- AVSS no pasa de 0 V ni se sale de los límites al apagar, quitar la batería, reencender tras 1, 5, 15 y 50 ms, ni al pasar de 3,15 a 4,4 V o al revés.
- Con paso de cálculo cuatro veces menor, mismo resultado.
- En estos casos el diodo de TI no llega a hacer falta; se mantiene por prudencia.

## Averías con VSYS a 4,4 V

Límites absolutos del ADS1299: 5,5 V entre AVDD y AVSS, AVSS de −3 a +0,2 V y DVDD 3,9 V.

| Avería | Resultado | ¿ADS1299 a salvo? |
|---|---|---|
| Inversor parado, o regulador negativo abierto | se apaga todo; AVSS no pasa de 0 V | sí |
| Regulador negativo sin arrancar | todo queda a 0 V | sí |
| Regulador positivo abierto | se apaga la parte digital | sí |
| NPN o PNP del permiso en corto | sigue funcionando; AVSS llega a +0,07 V al encender | sí, pero la avería queda oculta |
| Regulador negativo en corto | 6,66 V; AVSS −4,17 V | **no** |
| Regulador positivo en corto | 6,76 V | **no** |
| Inversor en corto con su entrada | AVSS +0,35 V | **no** |
| Regulador digital en corto | DVDD 4,39 V | **no** |

## Corriente por los electrodos

Supone que el ADS1299 se avería y une sus patillas con las tensiones más alejadas que tiene, contando los 3,0 V digitales. Cuerpo de 0 Ω y resistencias al −1 %. Corrige cálculos anteriores, que solo contaban AVDD y AVSS.

| Resistencia | Ruido 65 Hz / 100 Hz | Rechazo de 50 Hz sin BIAS (peor / equilibrado) | ADS1299 averiado, 5,6 V | Además, regulador en corto, 7,4 V |
|---|---|---|---|---|
| 62 kΩ (v0.2) | 0,39 / 0,49 µV | 51 / 65 dB | 83 µA | 110 µA |
| 120 kΩ | 0,53 / 0,65 µV | 46 / 59 dB | 43 µA | 57 µA |
| 130 kΩ | 0,55 / 0,68 µV | 45 / 58 dB | 40 µA | 53 µA |
| **150 kΩ** | **0,59 / 0,73 µV** | **44 / 57 dB** | **35 µA** | **46 µA** |

- Es la corriente por **un** electrodo. La **suma** por el cuerpo, con seis patillas contra seis, llega a 113 y 149 µA con 150 kΩ.
- Objetivo propio: 50 µA. **Un laboratorio debe confirmar el límite, su edición y si se aplica por electrodo o a la suma.**
- BIAS con 150 kΩ en todo: margen de fase de 46° en el uso previsto y 20° en los casos extremos (antes 49° y 21°).

## Ruido del inversor

- A 40-80 kHz, el filtro digital del ADS1299 atenúa al menos 126 dB a 1000 muestras/s y 144 dB a 500 (cálculo sinc³).
- **Riesgo que queda:** armónicos junto a 1,024 MHz, la frecuencia del modulador. Ahí el filtro no ayuda y pueden aparecer dentro del EEG. Las fichas no permiten calcularlo: hay que **medirlo**, comparando con una fuente ±2,5 V silenciosa.

## Comparación con un segundo convertidor (propuesta de ChatGPT)

Propone un segundo TPS63802 a 3,82 V solo para la parte analógica, y encender cada tensión desde el programa.

| | Esta propuesta | Con segundo TPS63802 |
|---|---|---|
| Margen del −2,5 V, peor inversor | 0,53 V a 3,4 V de VSYS; 0,28 V a 3,15 V | 0,95 V con cualquier batería |
| Fuentes conmutadas nuevas junto al EEG | LM2664 | LM2664 y otro convertidor de 1,4-2,1 MHz |
| Encendido en orden | por circuito | por programa |

Se descarta por ahora. Su frecuencia típica va de 1,4 a 2,1 MHz según la tensión de entrada, y puede cruzar los 2,048 MHz, el doble de la del modulador del ADS1299: una mezcla ahí cae dentro del EEG. **U4 ya tiene ese mismo riesgo** y hay que medirlo. Se toman de esa propuesta la conexión del pin SD y los condensadores NR.

## Rechazo de 50 Hz: el punto más débil

Con 150 kΩ y SRB2, la referencia carga con las ocho entradas (160 pF) y cada electrodo con una (20 pF). Ese desequilibrio limita el rechazo. Cálculo con electrodos de 5 a 50 kΩ, sin contar BIAS:

| Solución | Rechazo |
|---|---|
| Como está | 41 a 44 dB |
| 148 pF añadidos en cada electrodo (desajuste del 5 %) | 51 a 80 dB |
| Amplificador seguidor en la referencia (25 pF supuestos) | 64 a 88 dB |

BIAS añade 8 a 15 dB con 47 nF. Con 100 nF añade 5 a 10 dB, pero su margen de fase sube de 46/20° a 61/30°. El objetivo de 90 dB que propone ChatGPT no se alcanza de forma garantizada en este cálculo. El seguidor ya está elegido y calculado, con hipótesis más completas, en [referencia.md](../referencia.md).

## Hasta dónde fiarse

El modelo es propio. Sirve para márgenes, orden y averías; no demuestra estabilidad de reguladores, ruido, temperatura ni efectos de la placa. Los 80 mA del resto del equipo y la capacidad de VSYS son supuestos.

## Al pasarlo al esquema

1. Quitar U5, L2, FB1, U6 y U7; añadir lo de arriba.
2. Separar AVSS de masa patilla a patilla, según la figura 78 del ADS1299.
3. Resistencias de 150 kΩ y protectores bidireccionales; mirar su fuga: 10 nA son 1,5 mV con 150 kΩ.
4. Puntos de medida de VSYS, entrada y salida de cada regulador y 3,0 V, con masa al lado.
5. Poder desconectar el inversor y meter una fuente externa de ±2,5 V, para la prueba de ruido.

## Repetirla

```powershell
python casos_simple.py
python lanza.py 8 n315_peor.cir neg_corto.cir bateria.cir
python analiza_simple.py n315_peor.txt neg_corto.txt bateria.txt
```
