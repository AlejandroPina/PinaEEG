# Alimentación para banco · revisión con regulación adicional

[Proyecto KiCad 10](fuente/Fuente.kicad_pro) y [esquema parcial](fuente/Fuente.kicad_sch). Abrir con Pina.kicad_sym y sym-lib-table en el mismo directorio. La hoja contiene 41 componentes, desde el conector de pilas hasta las redes 3V3 y AVDD. No tiene huellas ni el resto del EEG. Referencias de interruptores, F1 y D1 provisionales. Números de contactos de interruptores y conector definidos funcionalmente hasta elegir pieza. El fusible debe proteger también el cable desde su origen.

## Qué motiva el cambio

[TI TPS63070, pp. 3–4, 7, 13 y 17](https://www.ti.com/lit/ds/symlink/tps63070.pdf). El apartado 8.4.8 explica que una medida interna de VOUT actúa si FB queda abierto. No encontré un máximo garantizado de esa protección que permita mantener el ADS1299 por debajo de 5,5 V. Los 12 V en VOUT son un límite absoluto del convertidor. Usar ese valor como tensión de disparo sería erróneo.

En la versión directa el ADS recibe el escalón a través de R13. En la nueva propuesta U3 es el TPS63070 ajustable y U4 es un TPS7A2450 fijo. Se añade una segunda regulación que soporta una entrada elevada y se utiliza el comparador libre del supervisor para cortar las dos ramas. Coste adicional de 11 posiciones contando también las modificaciones del arranque. La salida limpia y la protección efectiva deberán medirse.

## Esquema y cálculos

- U3 en PWM forzado. R10 = 130 kΩ y R11 = 20 kΩ al 0,1 %. PRE6 = 0,8 × (1 + 130/20) = 6 V. Con ±1 % en la referencia y 100 nA de fuga aplicados en ambos sentidos, 5,917–6,084 V en continua. Reservar margen para regulación de línea, carga, rizado y transitorios. En la versión ajustable comprobar C efectiva en PRE6 ≥ 10 veces L efectiva en µH y ≥ 15 µF. Con 1,8 µH se requieren 18 µF. Confirmar con polarización real y temperatura.
- R13 = 4,7 Ω al 1 % y C14 = 4,7 µF nominales antes de U4. A 20 mA totales se estiman ≥ 5,822 V en IN. Verificar al menos 1 µF útil en C14. Para el regulador fijo, IN y EN a VIN_LDO, 2 y 4 a masa, 5 a AVDD. C15 = 2,2 µF local más desacoplos del ADS. Mantener el conjunto dentro de la recomendación de 50 µF efectivos. R14 aporta aproximadamente 1,06 mA a 5 V. Incluirlo al calcular consumo.
- [TI TPS7A24, pp. 3–6, 14–15 y 22](https://www.ti.com/lit/ds/symlink/tps7a24.pdf). Entrada recomendada hasta 18 V. Una suma conservadora de precisión ±1,25 %, línea ±0,25 % y carga ±0,5 % da 4,90–5,10 V en las condiciones especificadas. La tabla usa EN a 2 V y 2,2 µF en salida. Validar EN unido a IN y carga capacitiva real. La cifra de ruido de 300 µV RMS corresponde a 1,24 V y 10 Hz–100 kHz. Medir ruido referido a la entrada del EEG en 1–70 Hz frente a alimentación lineal.
- D1 conduce de OUT a IN según la figura 8-1. Medir corriente y diferencia OUT−IN al retirar pilas y con entrada cortocircuitada. El máximo absoluto es VIN + 0,3 V en OUT. Comprobar caída real de D1 en el pulso, fugas y disipación antes de asignar referencia.
- [TI TPS3700DDC, pp. 4–7](https://www.ti.com/lit/ds/symlink/tps3700.pdf). R7/R8 = 150 kΩ/10 kΩ al 0,1 % desde PRE6 a INB− y masa. OUTB a RUN en paralelo con OUTA. Umbral estimado 6,322–6,478 V. El retardo de 18 µs de tabla a 10 mV de sobreexcitación es típico. Con 1 A de carga neta de un condensador de 20 µF durante 18 µs se añadirían 0,9 V. El umbral no limita el pico. Ensayar primero con cargas artificiales. Verificar inyección en INB− si PRE6 persiste al perder VBAT.

## Arranque y apagado

SW1 desconecta las pilas. Al cerrarlo, pulsar START y soltar una vez estabilizada la alimentación. En reposo SW2 conecta R4 a RUN a través de R2. Pulsado conecta R4 a VBAT a través de R3. R2 y R3 limitan la corriente aunque los contactos se solapen. R1 eleva RUN desde VBAT. R5 y R6 forman el divisor de UV, C1 de 100 nF filtra UV. OUTA mantiene RUN bajo tras un corte suficientemente largo. El objetivo es que la recuperación de las pilas por sí sola no rearme el circuito.

| Condición | Tensión estática calculada en VBAT |
|---|---:|
| Arranque pulsado | 4,626–4,744 V |
| Corte con pulsador retenido | 4,520–4,697 V |
| Corte en marcha | 4,513–4,704 V |
| Rearme teórico desde RUN bajo con pulsador suelto | 7,526–7,892 V |

El rearme supera los 6,4 V de estudio. Es una extrapolación matemática. No aplicar esa tensión a las pilas. [Cálculos](comprobar.py) con VIT+ de 396–404 mV y VIT− de 387–400 mV, entradas de ±25/15 nA, carga de RUN supuesta ±1,8 µA y nivel bajo 0–250 mV. Las condiciones de ficha no coinciden todas entre sí. La constante de UV en marcha es aproximadamente 0,91 ms. Medir rebote, apertura entre contactos, reinserción rápida, caída de pilas y subida lenta. Al pasar por el estado abierto del pulsador, la pérdida temporal de la realimentación puede producir un corte. Un disparo corto de OUTB podría terminar antes de que C1 descargue y permitir reintentos. START retenido también puede permitir ciclos. La verificación estática no acredita enclavamiento dinámico. En reposo tras cortar, R1 consume aproximadamente 0,45 mA a 4,5 V. Abrir SW1 para almacenamiento. El supervisor solo mide el paquete completo.

## Fallos que siguen abiertos

1. Puente IN–OUT en U4 con U3 sano. AVDD podría alcanzar aproximadamente 6 V, superar el máximo absoluto del ADS y dañar el OPA. El umbral de PRE6 no detectaría el puente. Comprobar con cargas sustitutas y revisar los caminos derivados del daño.
2. Fallo de U3 con U4 sano. Medir PRE6, VIN_LDO, AVDD, RUN y 3V3 en FB abierto, FB a masa y encendido sobre avería. El filtro y el LDO aportan margen, sin garantía ante el transitorio. Registrar la temperatura de R13 y U4. A 12 V hipotéticos y 20 mA, U4 disiparía unos 0,14 W.
3. Puente de PRE6 a un electrodo. Con dos tramos de 68 kΩ al −0,1 % y 6,478 V resultarían 47,68 µA. A 12 V de prueba matemática hasta tres tramos darían 58,88 µA. Evitar cualquier proximidad de PRE6 y VBAT a conectores y redes de entrada. Mantener análisis por trayecto y por retorno agrupado. El criterio interno de 50 µA no acredita seguridad.
4. PG_PRE6 a GPIO14 solo supervisa el convertidor anterior al LDO. No habilitar adquisición basándose únicamente en PG. Verificar pérdida de AVDD con 3V3 presente y viceversa. Probar sin personas.

La estimación anterior de autonomía usaba 50 mW de salida analógica. Con 10 mA de carga útil más R14, PRE6 entrega aproximadamente 66,4 mW antes del divisor y corriente propia. Con 120 mA digitales y las eficiencias anteriores se obtendrían unas 13,7 h. Pendiente de medir en PWM.

## Reproducción

Ejecutar `python3 hardware/simple/comprobar.py`. Dentro de fuente, ejecutar `kicad-cli sch erc Fuente.kicad_sch` y `kicad-cli sch export netlist --format kicadxml Fuente.kicad_sch`. La revisión inicial usa KiCad 10.0.8 y símbolos locales provisionales, con varios pines pasivos. El ERC no comprueba las tensiones, polaridades físicas ni la idoneidad de las protecciones.
