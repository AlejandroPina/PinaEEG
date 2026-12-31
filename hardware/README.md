# Hardware de PinaEEG

Proyecto para **KiCad 10**: abrir `PinaEEG.kicad_pro`. **El esquema es la v0.86 y la placa sigue en la v0.2: no se corresponden.** Los Gerbers, la imagen, el presupuesto y el dossier también son de la v0.2. No fabricar.

| Hoja | Contenido |
|---|---|
| `alimentacion` | Pilas, corte por agotamiento, interruptor, 3,3 V digital y 3,85 V para lo analógico |
| `usb_datos` | USB de datos y su aislador |
| `alimentacion_analogica` | −2,5 V y +2,5 V del ADS1299, su orden de encendido y puntos de medida |
| `entradas_ads1299` | Conectores, protección, filtros, referencia, BIAS y ADS1299 |
| `esp32_microsd` | ESP32-S3, microSD, botones y conectores internos |

## Cómo se genera

El esquema sale de `herramientas/generar_esquema.py`. **Los cambios hechos a mano en KiCad se pierden al regenerar**: por ahora hay que cambiar el script. Antes de fabricar se congelarán los scripts y mandará KiCad.

`herramientas/construir.sh` regenera todo y se detiene si falla alguna comprobación:

- Ningún pin sin asignar ni red con un solo pin.
- ERC de KiCad sin errores ni avisos.
- Solo U2 cruza la barrera de aislamiento.
- La entrada de pilas, el corte, los reguladores y la secuencia tienen sus piezas, valores y conexiones.
- Los 16 caminos de electrodo a ADC llegan al pin correcto.
- Las piezas de la alimentación analógica, la referencia y las patillas de alimentación del ADS1299 coinciden con sus fichas.

`herramientas/revisar_masas.py` y los scripts de colocación y trazado son de la placa v0.2, con masas separadas: hay que adaptarlos a la masa única.

Esto comprueba conexiones, **no** que el circuito funcione: faltan revisión, prototipo y medidas.

## Valores calculados

| Punto | Cálculo | Resultado |
|---|---|---|
| Corte por pilas agotadas | U3, R4 a R7 | 4,22 V (4,12 a 4,34) |
| 3,3 V | 0,8 V × (1 + 31,6k/10k) | 3,33 V (3,25 a 3,41) |
| VSYS | 1,24 V × (1 + 21k/10k) | 3,84 V (3,73 a 3,96) |
| Corte por exceso en +3V3 | U16, R142 a R144 | 3,7 V (3,65 a 3,75) |
| Corte si se pasan ±2,5 V | U18, R171 a R174 | +2,67 a +2,74 V; −2,69 a −2,94 V |
| Corte por exceso en VSYS | 0,4 V × 11 | 4,4 V (4,24 a 4,53) |
| Frecuencia de U4 | R14 = 26,1k, ecuación 2 de la ficha | 800 kHz |
| Filtro de cada canal | 1/(2π × 2 × 186k × 58,5 pF), con 11,5 pF de entrada y pista | 7,3 kHz |
| EN del +2,5 V | 3,85 × 27/(10 + 27) | 2,8 V (mínimo 1,7 V) |
| Corriente de fallo por un electrodo | `calculos_v081.py` | 10 a 31 µA según la avería; ver [seguridad](../docs/seguridad_electrodos.md) |

Detalle y extremos: [`calculos_v081.py`](calculos/calculos_v081.py), [v0.82](calculos/calculos_v082.py), [v0.83](calculos/calculos_v083.py), [v0.84](calculos/calculos_v084.py), [v0.85](calculos/calculos_v085.py) y [v0.86](calculos/calculos_v086.py); respuestas [v0.81](revision/respuestas_v081.md), [v0.82](revision/respuestas_v082.md), [v0.83](revision/respuestas_v083.md), [v0.84](revision/respuestas_v084.md), [v0.85](revision/respuestas_v085.md) y [v0.86](revision/respuestas_v086.md).

## Placa (v0.2, desfasada)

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

- **Autoprueba en cada encendido:** poner `OVP_TEST` (IO2) en alto con `AN_EN` activo y comprobar que las tres tensiones caen. Si no caen, no medir.
- El ADS1299 arranca apagado. `AN_EN` enciende la parte analógica.
- U10 desconecta las señales de control cuando el ADS1299 está apagado. No activar resistencias internas en MISO ni DRDY.
- Activar la referencia interna de BIAS (`BIASREF_INT = 1`): el pin BIASREF está sin conectar.
- Cada canal que participe en BIAS debe sumar sus dos entradas (BIAS_SENSP y BIAS_SENSN). Con electrodos muy malos, usar menos canales (ver [`estabilidad_bias.py`](calculos/estabilidad_bias.py)).
- Apagar `AN_EN` si el ADS1299 deja de responder o los canales se saturan de forma anómala.
- **Comprobación de arranque:** a los 100 ms de activar `AN_EN`, leer IO5 (+2,5 V, dividido entre 2: 1,25 V), IO6 (−2,5 V: unos 0,98 V; con 0 V serían 1,98 V) e IO7 (digital del ADS1299, dividido entre 2: 1,25 V). Si alguna falla, bajar `AN_EN` en menos de 200 ms, avisar y no reintentar hasta el siguiente encendido. Vigilarlas también durante la medida.
- **Perro guardián siempre activo:** con R176 o C77 en corto, el inversor se sobrecarga. El firmware es solo un respaldo: falta un [corte independiente](revision/corte_inversor_v086.md).
- Después, esperar lo que pide el ADS1299 antes de soltar su reinicio, y solo entonces encender su referencia interna (`PD_REFBUF = 1`): arranca apagada.
- Dejar GPIO1 del ADS1299 quieto durante la medida: puede llegar a la referencia si se monta C89.
- Medir impedancia solo con 6 nA (6 y 24 µA superan el límite de uso normal), y releer el registro para comprobarlo.
- Pilas: IO1 mide VBAT × 1/3. Avisar a unos 4,5 V y cerrar la grabación: a unos 4,2 V el equipo se apaga de golpe.
- `ESP_CS` arranca en bajo: ponerlo en alto después de estabilizarse el ADS1299 y antes de usar el SPI.
- `USB_PIN` (IO16), en drenador abierto: bajarlo un momento y soltarlo hace que el PC vuelva a reconocer el equipo. Hace falta tras reiniciar el ESP32, porque el ADuM4160 mantiene la conexión.
- IO35, IO36 e IO37 quedan libres: los usa la PSRAM del módulo.

## Prueba con fuente externa

Para saber cuánto ruido mete el inversor: retirar R73, R76 y R79, y conectar una fuente silenciosa de ±2,5 V en J6. R73 para el inversor; R76 y R79 separan los reguladores.

## Huellas propias

Dibujadas a partir de los planos de fabricante; hay que contrastarlas con piezas reales antes de fabricar: XKB SS-12D10L5 (SW1), P1 Technologies 36619 y TI DW0016B de alto aislamiento (U2). El RI-16-2 del ADuM4160BRIZ (10,05 a 10,55 mm entre puntas) encaja, según el [plano de Analog Devices](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM2280_2281_2285_2286.pdf).

## Huellas de KiCad contrastadas

Comparadas con el plano del fabricante (patillas y medidas de soldadura). `herramientas/revisar_conectores.py` comprueba además en la placa las zonas sin pistas de J3, el borde de J1 y la antena de U9; si falla, no se generan los archivos de fabricación. No sustituye a probar con las piezas en la mano.

| Pieza | Documento | Resultado |
|---|---|---|
| U9, ESP32-S3-WROOM-1 | [Espressif v1.8](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), tabla 3-1 y fig. 11-1 | Coincide; 15 mm libres a la izquierda de la antena y borde de placa a la derecha |
| J1, GCT USB4105 | [Plano rev. B4](https://gct.co/files/drawings/usb4105.pdf) | Coincide; anclajes a 2,65 mm del borde (plano: 2,60) |
| J3, Hirose DM3AT-SF-PEJM5 | [Catálogo DM3](https://www.tme.com/Document/a83c224b06f959fbd72ccb08c9fbc272/DM3.pdf), p. 3 | Coincide; `SD_DET` baja a 0 con tarjeta |
| Q6, AO4407A | [AOS](https://www.aosmd.com/pdfs/datasheet/AO4407A.pdf), p. 1 | Patillas S 1 a 3, G 4 y D 5 a 8 |

## Pendiente antes de fabricar

1. **Revisión por una persona con experiencia en EEG o electrónica médica.**
2. Rehacer la placa desde el esquema v0.86, tras resolver los [bloqueos](revision/respuestas_v086.md) y el [registro de verificación](revision/registro_verificacion.md): masa única, U4 y el inversor lejos de los electrodos, y condensadores pegados a sus patillas.
3. **Montaje del 36619:** se suelda a mano. Confirmarlo con el montador, igual que SW1, que es de patillas.
4. Confirmar SW1 en corriente continua.
5. Taladros bajo U9 y rotación de cada pieza en el visor del montador.

## Pruebas de banco (primer prototipo, sin personas)

1. Antes de montar el ADS1299, o con fuente limitada: orden y valor de −2,5 y +2,5 V, y de la parte digital. AVSS nunca por encima de +0,2 V.
2. Corte a 4,2 V, sin rearranque, y vuelta solo al pulsar SW4. Consumo ya cortado.
3. Pilas al revés, apagado y encendido: corriente, BAT_F y VBAT.
4. U14 en corto provocado: VANA y tiempo de corte. R12 abierta: pico y duración en +3V3, sin el ESP32 montado.
5. Q7 y Q8 averiados: temperatura de R78 y corte del ESP32.
6. Frecuencia de U4 y ruido del ADS1299 con entradas en corto, con y sin radio, inversor y USB.
7. Consumo y autonomía reales.
8. Resistencia de cada electrodo, corriente normal y con averías, fuga de los protectores y aislamiento del USB.
