# Hardware de PinaEEG

Proyecto para **KiCad 10**: abrir `PinaEEG.kicad_pro`. Borrador v0.1: esquema y placa completos, sin revisar por un tercero ni fabricar.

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

Esto comprueba conexiones, **no** que el circuito funcione: faltan revisión, prototipo y medidas.

## Valores calculados

| Punto | Cálculo | Resultado |
|---|---|---|
| 3,3 V | 0,5 V × (1 + 511k/91k) | 3,31 V |
| Elevador | 0,595 V × (1 + 787k/100k) | 5,28 V |
| Entrada del cargador | 1610/4,7k | 343 mA típ. |
| Carga máxima | 890/2,2k | 405 mA |
| Fin de carga | 0,03 × 3k/2,2k | 41 mA |
| Tiempo máximo de carga | 10 × 48 × 68 s | 9,1 h |
| Filtro de cada canal | 1/(2π × 2 × 4,99k × 470 pF) | 34 kHz |
| Corriente de fallo por BIAS | 5,25 V/(107k − 1 %) | 49,6 µA |

La entrada del cargador se limita a unos 340 mA para que, con las pérdidas del DC/DC, el equipo no pase de los 500 mA de un puerto USB normal (estimado: 430 mA).

## Placa

![Cara superior](salidas/PinaEEG_placa_superior.png)

- 146 × 90 mm, 4 capas: señales, masa, alimentación y señales. Todas las piezas van en la cara superior.
- Barrera de 8,1 mm sin cobre en ninguna capa. Una regla del DRC exige 8 mm entre ambos lados, y se ha comprobado que salta al incumplirla.
- El aislador USB (ADuM4160BRIZ o ISOUSB111DWR) usa la huella de alto aislamiento de TI: la normal deja solo 7,3 mm.
- Masa analógica y digital separadas y unidas en NT1. Una zona impide que las pistas digitales crucen la parte analógica derecha.
- Los conectores quedan en este orden, de izquierda a derecha: BIAS, CH8 a CH5, CH4, CH4+, CH3, CH3+, CH2, CH2+, CH1, CH1+ y REF. Es el orden de los pines del ADS1299 y evita cruces.

`herramientas/trazar.sh` coloca y traza la placa con Freerouting 2.6.0, e importa el resultado. **Sobrescribe la placa.** Resultado del [DRC](salidas/DRC.rpt): 0 errores, 0 conexiones pendientes y 19 avisos de serigrafía sin efecto eléctrico.

## Fabricación

`herramientas/fabricacion.sh` genera en [`fabricacion/`](fabricacion/) los Gerbers, la lista y las posiciones para el montador, y el [presupuesto](fabricacion/PRESUPUESTO.md). Las referencias de compra están en `herramientas/piezas.csv`. **Son para pedir oferta, no para fabricar todavía.**

`herramientas/paquete_revision.py` crea el [dossier de revisión](revision/PinaEEG_revision.md).

## Condiciones para el firmware

- El ADS1299 arranca apagado. `AN_EN` enciende la parte analógica.
- Con `AN_EN` apagado, SCLK, MOSI, CS, START, RESET y PWDN deben estar a nivel bajo o en alta impedancia, para no alimentar el ADS1299 por sus entradas.
- Apagar `AN_EN` si el ADS1299 deja de responder o los canales se saturan de forma anómala.
- Medir impedancia solo con 6 nA.
- El ADuM4160 conecta el USB en cuanto hay tensión en los dos lados; el firmware no controla ese momento.
- IO35, IO36 e IO37 quedan libres: los usa la PSRAM del módulo.

## Huellas propias

Dibujadas a partir de los planos de fabricante; hay que contrastarlas con piezas reales antes de fabricar: Traco THM 3WI, P1 Technologies 36619, TI DLA0010A (TPS63802) y TI DW0016B de alto aislamiento (U2). El ADuM4160BRIZ usa el encapsulado RI-16-2: contrastar con su plano.

## Pendiente antes de fabricar

1. **Revisión por una persona con experiencia en EEG o electrónica médica.** El trazado es automático: conviene mirar los convertidores (U4 y U5) y las entradas.
2. **Avería interna del ADS1299:** la resistencia de BIAS no la cubre. Ver [`docs/seguridad_electrodos.md`](../docs/seguridad_electrodos.md).
3. **Montaje del 36619:** se suelda a mano. Confirmarlo con el montador.
4. Fuga de los protectores TPD4E05U06 y su efecto en potenciales lentos.
5. Los puntos de los canales 5 a 8 (segundo polo) no tienen protección ESD.
6. Descargas ESD entre los dos lados de la barrera.
7. Condensadores cerámicos: comprobar cuánta capacidad pierden a su tensión de trabajo, sobre todo C51 (100 µF, 6,3 V).
8. Batería: comprobar la polaridad del cable con el rótulo de la placa, porque los conectores JST no la tienen normalizada. Debe llevar protección y NTC de 10 kΩ. Sin NTC no carga, salvo que se monte R7.
9. Modo del TPS63802: forzado a PWM, con ruido más predecible pero mayor consumo en reposo.
10. Taladros de 0,2 mm bajo el ESP32-S3: confirmar que el fabricante los acepta sin sobrecoste.
11. Rotación de cada pieza en el visor del montador.
12. Vías térmicas bajo U3 y U9: pedir que vayan tapadas.
