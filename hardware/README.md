# Hardware de PinaEEG

Proyecto para **KiCad 10**: abrir `PinaEEG.kicad_pro`. Borrador v0.1, sin PCB y sin validar.

| Hoja | Contenido |
|---|---|
| `alimentacion` | USB-C, aislador de datos, DC/DC aislado, cargador, 3,3 V digital y 5 V analógico |
| `entradas_ads1299` | Conectores, protección, filtros, referencia, BIAS y ADS1299 |
| `esp32_microsd` | ESP32-S3, microSD, botones y conectores internos |

## Cómo se genera

El esquema sale de `herramientas/generar_esquema.py`. **Los cambios hechos a mano en KiCad se pierden al regenerar**: por ahora hay que cambiar el script. Al empezar la PCB se congelará el script y mandará KiCad.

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
| Filtro de cada electrodo | 1/(2π × 4,99k × 1 nF) | 32 kHz |

La entrada del cargador se limita a unos 340 mA para que, con las pérdidas del DC/DC, el equipo no pase de los 500 mA de un puerto USB normal (estimado: 430 mA).

## Condiciones para el firmware

- El ADS1299 arranca apagado. `AN_EN` enciende la parte analógica.
- Con `AN_EN` apagado, SCLK, MOSI, CS, START, RESET y PWDN deben estar a nivel bajo o en alta impedancia, para no alimentar el ADS1299 por sus entradas.
- IO35, IO36 e IO37 quedan libres: los usa la PSRAM del módulo.

## Huellas propias

Dibujadas a partir de los planos de fabricante; hay que contrastarlas con piezas reales antes de fabricar: Traco THM 3WI, P1 Technologies 36619 y TI DLA0010A (TPS63802).

## Pendiente antes de la PCB

1. **Corriente de fallo en los electrodos.** Con 4,99 kΩ, un fallo interno que ponga 5 V en un electrodo daría hasta 1 mA; por BIAS (10 kΩ), 0,5 mA. IEC 60601-1 fija un orden de 50 µA en continua para primer fallo. Subir las resistencias añade ruido. Hay que decidir la estrategia y confirmarla con la norma.
2. **Montaje del 36619.** El plano indica que no sirve para soldadura por ola y remite a los modelos 41828 y 41829. Hay que consultarlo con el montador.
3. Fuga de los protectores TPD4E05U06 y su efecto en potenciales lentos.
4. Los puntos de los canales 5 a 8 (segundo polo) no tienen protección ESD.
5. Descargas ESD entre los dos lados de la barrera.
6. Referencias exactas de pasivos y bobinas, tensión de los condensadores y huella de L1 y L2.
7. Batería: la polaridad del conector JST no está normalizada, y debe llevar protección y NTC de 10 kΩ. Sin NTC no carga, salvo que se monte R7.
8. Modo del TPS63802: forzado a PWM, con ruido más predecible pero mayor consumo en reposo.
