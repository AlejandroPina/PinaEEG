# Hardware de PinaEEG

Proyecto para **KiCad 10**: abrir `PinaEEG.kicad_pro`. Borrador v0.2: esquema y placa completos, sin revisar por un tercero ni fabricar.

| Hoja | Contenido |
|---|---|
| `alimentacion` | USB-C, aislador de datos, DC/DC aislado, cargador, 3,3 V digital y 5 V analógico |
| `entradas_ads1299` | Conectores, protección, filtros, referencia, BIAS y ADS1299 |
| `esp32_microsd` | ESP32-S3, microSD, botones y conectores internos |

## Cómo se genera

El esquema sale de `herramientas/generar_esquema.py`. **Los cambios hechos a mano en KiCad se pierden al regenerar**: por ahora hay que cambiar el script. Antes de fabricar se congelarán los scripts y mandará KiCad.

`herramientas/construir.sh` regenera todo y se detiene si falla alguna comprobación:

- Ningún pin sin asignar ni red con un solo pin.
- ERC de KiCad sin errores ni avisos.
- Solo U2 y PS1 cruzan la barrera de aislamiento.
- Los 16 caminos de electrodo a ADC llegan al pin correcto.

`herramientas/revisar_masas.py` comprueba en la placa que cada señal corre sobre su propia masa, algo que el DRC de KiCad no mira. Falla si no se cumple.

Esto comprueba conexiones, **no** que el circuito funcione: faltan revisión, prototipo y medidas.

## Valores calculados

| Punto | Cálculo | Resultado |
|---|---|---|
| 3,3 V | 0,5 V × (1 + 511k/91k) | 3,31 V |
| Elevador | 0,595 V × (1 + 47k/5,9k) | 5,33 V (5,19 a 5,48 V). **Con poca carga sube más: picos simulados de 5,62 V.** Corrección propuesta y sin aplicar en [`calculos/simulacion`](calculos/simulacion/README.md) |
| Entrada del cargador | 1525/4,7k | 324 mA típ. |
| Carga máxima | 890/2,2k | 405 mA |
| Fin de carga | 0,03 × 3k/2,2k | 41 mA |
| Tiempo máximo de carga | 10 × 48 × 68 s | 9,1 h |
| Filtro de cada canal | 1/(2π × 2 × 62k × 47 pF) | 27 kHz |
| Corriente de fallo por BIAS | 5,25 V/(120k − 1 %) | 44,2 µA |
| Corriente de fallo entre dos electrodos | 5,25 V/(2 × 62k − 1 %) | 42,8 µA |

La entrada del cargador se limita a unos 324 mA para que, con las pérdidas del DC/DC, el equipo no pase de los 500 mA de un puerto USB normal (estimado: 410 mA).

## Placa

![Cara superior](salidas/PinaEEG_placa_superior.png)

- 146 × 90 mm, 4 capas: señales, masa, alimentación y señales. Todas las piezas van en la cara superior.
- Barrera de 8,1 mm sin cobre en ninguna capa. Una regla del DRC exige 8 mm entre ambos lados, y se ha comprobado que salta al incumplirla.
- El aislador USB (ADuM4160BRIZ o ISOUSB111DWR) usa la huella de alto aislamiento de TI: la normal deja solo 7,3 mm.
- Masa analógica y digital separadas y unidas en NT1. La masa digital entra bajo el lado digital del ADS1299, y sus señales no cruzan la parte analógica.
- Los conectores quedan en este orden, de izquierda a derecha: BIAS, CH8 a CH5, CH4, CH4+, CH3, CH3+, CH2, CH2+, CH1, CH1+ y REF. Es el orden de los pines del ADS1299 y evita cruces.

`herramientas/trazar.sh` coloca y traza la placa con Freerouting 2.6.0, e importa el resultado. **Sobrescribe la placa.** Resultado del [DRC](salidas/DRC.rpt): 0 errores, 0 conexiones pendientes y 4 avisos de serigrafía sin efecto eléctrico.

## Fabricación

`herramientas/fabricacion.sh` genera en [`fabricacion/`](fabricacion/) los Gerbers, la lista y las posiciones para el montador, y el [presupuesto](fabricacion/PRESUPUESTO.md). Las referencias de compra están en `herramientas/piezas.csv`. **Son para pedir oferta, no para fabricar todavía.**

`herramientas/paquete_revision.py` crea el [dossier de revisión](revision/PinaEEG_revision.md).

## Condiciones para el firmware

- El ADS1299 arranca apagado. `AN_EN` enciende la parte analógica.
- U10 desconecta las señales de control cuando el ADS1299 está apagado. No activar resistencias internas en MISO ni DRDY.
- Activar la referencia interna de BIAS (`BIASREF_INT = 1`): el pin BIASREF está sin conectar.
- Cada canal que participe en BIAS debe sumar sus dos entradas (BIAS_SENSP y BIAS_SENSN). Con electrodos muy malos, usar menos canales (ver [`estabilidad_bias.py`](calculos/estabilidad_bias.py)).
- Apagar `AN_EN` si el ADS1299 deja de responder o los canales se saturan de forma anómala.
- Medir impedancia solo con 6 nA, y releer el registro para comprobarlo.
- Activar el USB del ESP32 solo si `~PGOOD` indica que hay tensión USB.
- Q1 anuncia el USB solo si el equipo está encendido y llega tensión por USB.
- IO35, IO36 e IO37 quedan libres: los usa la PSRAM del módulo.

## Huellas propias

Dibujadas a partir de los planos de fabricante; hay que contrastarlas con piezas reales antes de fabricar: Traco THM 3WI, P1 Technologies 36619, TI DLA0010A (TPS63802) y TI DW0016B de alto aislamiento (U2). El RI-16-2 del ADuM4160BRIZ (10,05 a 10,55 mm entre puntas) encaja, según el [plano de Analog Devices](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM2280_2281_2285_2286.pdf).

## Huellas de KiCad contrastadas

Comparadas con el plano del fabricante (patillas y medidas de soldadura). `herramientas/revisar_conectores.py` comprueba además en la placa las zonas sin pistas de J3, el borde de J1 y la antena de U9; si falla, no se generan los archivos de fabricación. No sustituye a probar con las piezas en la mano.

| Pieza | Documento | Resultado |
|---|---|---|
| U9, ESP32-S3-WROOM-1 | [Espressif v1.8](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), tabla 3-1 y fig. 11-1 | Coincide; 15 mm libres a la izquierda de la antena y borde de placa a la derecha |
| J1, GCT USB4105 | [Plano rev. B4](https://gct.co/files/drawings/usb4105.pdf) | Coincide; anclajes a 2,65 mm del borde (plano: 2,60) |
| J3, Hirose DM3AT-SF-PEJM5 | [Catálogo DM3](https://www.tme.com/Document/a83c224b06f959fbd72ccb08c9fbc272/DM3.pdf), p. 3 | Coincide; `SD_DET` baja a 0 con tarjeta |
| Q1, AO3401A | [AOS rev. 3.1](https://aosmd.com/sites/default/files/res/data_sheets/AO3401A.pdf), p. 1 | Patillas G, S y D correctas |

## Pendiente antes de fabricar

1. **Revisión por una persona con experiencia en EEG o electrónica médica.** El trazado es automático: conviene mirar los convertidores (U4 y U5) y las entradas.
2. **Avería interna del ADS1299:** con 62 kΩ, unos 43 µA si fallan dos patillas, pero hasta 78 µA por electrodo si fallan muchas. Ver [`docs/seguridad_electrodos.md`](../docs/seguridad_electrodos.md).
3. **Montaje del 36619:** se suelda a mano. Confirmarlo con el montador.
4. Fuga de los protectores TPD4E05U06 y su efecto en potenciales lentos.
5. C51 está a unos 8 mm de su patilla y con vías: medir el ruido y acercarlo si influye.
   Los puntos de los canales 5 a 8 (segundo polo) no tienen protección ESD.
6. Descargas ESD entre los dos lados de la barrera.
7. Condensadores cerámicos: comprobar cuánta capacidad pierden a su tensión de trabajo, sobre todo en los convertidores. C51 trabaja a cerca de 1,2 V, así que su pérdida debería ser pequeña.
8. Batería: comprobar la polaridad del cable con el rótulo de la placa, porque los conectores JST no la tienen normalizada. Debe llevar protección y NTC de 10 kΩ. Sin NTC no carga; no montar R7 con una batería real.
9. Modo del TPS63802: forzado a PWM, con ruido más predecible pero mayor consumo en reposo.
10. Taladros de 0,2 mm bajo el ESP32-S3: confirmar que el fabricante los acepta sin sobrecoste.
11. Rotación de cada pieza en el visor del montador.
12. Consumo USB: la norma limita a 100 mA antes de que el PC configure el equipo y este diseño puede pedir más. Medirlo; muchos puertos lo toleran.
13. Vías térmicas bajo U3 y U9: pedir que vayan tapadas.
