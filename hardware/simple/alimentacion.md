> **Comparación inicial.** La variante B directa queda como referencia de ensayo. La hoja KiCad actual usa [B con regulación adicional](proteccion.md). El programa alimentacion.py reproduce la comparación original.

# Alimentación de PinaEEG Simple · decisión preliminar

Se propone estudiar primero B, con un convertidor dedicado a la rama analógica. A queda como comparación de banco. La conexión C directa queda descartada. Alcance de esta revisión: alimentación analógica, sin validación física. Las salidas KiCad heredadas no representan esta propuesta.

## Condiciones comunes

Cuatro AA NiMH comerciales en serie con carga externa. Barrido exploratorio de 4,0 a 6,4 V en el portapilas. Son hipótesis de cálculo, no límites de descarga recomendados para una celda. Comprobar tensión bajo pulsos, diferencias entre pilas, inversión individual, caída en protecciones y corte por descarga. El valor total puede ocultar una celda agotada.

Dos ramas después de la protección de pilas y del interruptor general. Una digital de 3,3 V para ESP32-S3, lado local del USB aislado, DVDD del ADS1299 y microSD opcional. Otra para el circuito analógico. La fuente digital queda por dimensionar con los picos de radio y escritura. Mantener el aislamiento USB en placa y el lado del PC alimentado desde VBUS. Estudiar cable, blindaje, masas y rutas de servicio en conjunto.

[ADS1299, SBAS499C](https://www.ti.com/lit/ds/symlink/ads1299.pdf), pp. 7–8, 11, 33 y 70–71. AVDD−AVSS debe quedar en 4,75–5,25 V, máximo absoluto 5,5 V. DVDD respecto a DGND 1,8–3,6 V y AVDD−DVDD entre −2,1 y 3,6 V en funcionamiento. Los 7,14 mA son típicos con BIAS apagado. Se exploran 0–20 mA en B, sin atribuir ese máximo al fabricante.

## A · Dos reguladores de ±2,5 V e inversor

Desde 3,3 V regulados, TPS73225 en la rama positiva y LM2664 seguido de TPS72325 en la negativa como candidatos heredados. [LM2664, SNVS005E](https://www.ti.com/lit/ds/symlink/lm2664.pdf), p. 5, alimentación hasta 5,5 V. Por ello se evita conectar el inversor directamente a las cuatro pilas. Los 12 y 25 Ω de salida corresponden a la prueba a 40 mA. Usarlos a otra corriente solo aproxima tendencias.

Con 4,7 Ω a cada lado del inversor y corrientes de entrada y salida supuestas iguales, margen para el regulador negativo ≈ 3,3 − 2,5 − I × (9,4 + Rout). Con 25 Ω salen 456 mV a 10 mA y 112 mV a 20 mA. Faltan rizado, caídas dinámicas, consumo propio y validación de los dos reguladores. Ventaja de A: modo común centrado en cero. Costes: tres integrados analógicos, carga adicional sobre 3,3 V y secuencia de dos polaridades.

## B · 5 V unipolares con filtro pasivo

[TI TPS630701, SLVSC58B](https://www.ti.com/lit/ds/symlink/tps63070.pdf), pp. 3–4, 7, 12 y 26–27, figura 37 y tabla 8. El modelo fijo de 5 V admite entrada de 2 a 16 V. En PWM su precisión en continua es ±1 %. El oscilador figura entre 2,1 y 2,7 MHz. Verificar el espectro en el cruce entre reducción y elevación.

| Conexión propuesta | Implementación inicial |
|---|---|
| VIN 12 y 13 | Pilas protegidas y conmutadas. 2 × 10 µF más 10 µF local, nominales de la tabla 8. |
| L1 11 y L2 9 | Bobina entre ambos de 1,5 µH. Comprobar saturación en arranque y fallo. |
| VAUX 3 | 100 nF a masa, sin otra carga. |
| PS/SYNC 1 y VSEL 15 | A masa. PWM forzado. FB2 6 abierto. |
| GND 4 y PGND 10 | Masa local del EEG. Reducir el área del lazo de potencia. |
| VOUT 7 y 8 | Red 5V_RAW. 3 × 22 µF más 10 µF local, nominales de partida. |
| FB 5 | Directo a 5V_RAW antes del filtro, toma alejada del nodo de conmutación. |
| EN 14 y PG 2 | EN a RUN. PG a GPIO14 con 10 kΩ a 3V3 según [integración](integracion.md). |
| 5V_RAW a AVDD | 4,7 Ω al 1 % en serie. Objetivo de 22 µF efectivos totales después de la resistencia contando desacoplos. |
| ADS1299 | AVDD1 en estrella con AVDD y AVSS1 con AVSS. AVSS, VREFN y DGND a 0 V local. 10 µF y 100 nF locales por alimentación según TI, p. 70. BIASREF interno al punto medio, aproximadamente 2,5 V. |

Para 1,8 µH efectivos máximos de diseño se requieren al menos 27 µF efectivos en 5V_RAW por la regla de 15 µF/µH de TI, p. 27. Con 76 µF nominales hay que retener al menos 35,53 %. Verificar curvas a 5 V, temperatura, tolerancias y envejecimiento. Excluir del cómputo los condensadores detrás de 4,7 Ω.

### Cálculo reproducible

Ejecutar `python3 hardware/simple/alimentacion.py`. Se han evaluado las esquinas de tensión y resistencia. AVDD = 5 × (1 ± 0,01) − I × 4,7 × (1 ± 0,01).

| Carga | AVDD mínima | AVDD máxima |
|---|---:|---:|
| 0 mA | 4,950 V | 5,050 V |
| 10 mA | 4,903 V | 5,003 V |
| 20 mA | 4,855 V | 4,957 V |

A 20 mA quedan 105 mV hasta el mínimo. Para el conjunto de cargas quedan 200 mV hasta el máximo en el extremo de carga nula. Estos márgenes deben absorber transitorios, rizado y pérdidas adicionales.

El RC ideal de 4,7 Ω y 22 µF da 1,54 kHz de corte y 62,7 dB de atenuación a 2,1 MHz. A 50 Hz la atenuación es prácticamente cero. La inductancia parásita, las masas y el acoplamiento al cable impiden inferir el ruido EEG de esta cuenta. Con 10 mA a 5 V y pilas a 4,8 V, eficiencias hipotéticas de 50/70/90 % implican 20,83/14,88/11,57 mA solo en esta rama. Medir potencia de entrada en PWM a carga ligera antes de estimar autonomía. Coste económico pendiente de cotizar con lista completa y cantidades iguales.

### Condiciones para conservar B

- El TPS630701 carece de descarga automática de salida (p. 3). Comprobar pérdida de pilas, apagado y reencendido rápido con las dos ramas, VCAP1, SPI y USB conectado. El ADS1299 exige entradas bajas hasta estabilización y reset tras el mayor de 2^18 ciclos y la subida de VCAP1 por encima de 1,1 V (p. 70). Definir el circuito de habilitación, descarga y estado de los GPIO antes de cerrar el esquema.
- El nuevo modo común obliga a recalcular fugas de protectores, rutas de REF, BIAS y entradas bipolares, y fallos a masa o a las pilas. Un puente de entrada a salida del convertidor puede aplicar más de 5,5 V al ADS1299. La resistencia de filtro apenas reduce esa tensión a poca carga. Evaluar por separado protección de electrónica y corriente por cada electrodo y retornos agrupados.
- Comparar con fuente lineal de banco en el mismo nodo, desconectando el convertidor. Medir entradas cortocircuitadas internamente y luego en conectores con simulador a modo común válido. Registrar espectro 0,1–100 Hz y RMS 1–70 Hz a 250, 500 y 1000 muestras/s. Barrer pilas alrededor de 5 V, radio, USB y escrituras SD. Objetivo provisional de sistema 0,5 µV RMS, sujeto al ruido de las resistencias. Medir antes la contribución de la fuente por separado.

## C · Punto medio directo entre dos parejas de AA

Con celdas iguales, 4,75/4 a 5,25/4 exige 1,1875–1,3125 V por pila. A 1,2 V quedan 50 mV por abajo. A 1,35 V se alcanzan 5,4 V y a 1,5 V se alcanzan 6 V, por encima del máximo absoluto. Dos reguladores lineales tampoco pueden sostener ±2,5 V desde dos parejas de 2,4 V. Alimentar la electrónica digital desde una sola mitad agravaría el desequilibrio. Se descarta la toma directa.

## Decisión pendiente de medidas

B reduce de tres a uno los integrados de generación analógica frente a A, contando la rama digital común aparte. El ahorro total dependerá de la secuencia, protección, tamaño de bobina y condensadores. Si el ruido de B resulta excesivo, comparar con A y con una etapa de regulación lineal posterior dimensionada para su margen real. Solo banco con cargas artificiales.
