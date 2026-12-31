# Integración eléctrica de PinaEEG Simple · propuesta para banco

Esta revisión define conexiones para dibujar el esquema. Las comprobaciones son estáticas. [Recuento](recuento.csv) de 167 posiciones previstas sin microSD y 175 con ella. Incluye conectores y una posición para fusible. Excluye pilas, portapilas externo, puntos de cobre, condensador opcional de 15 pF y protecciones adicionales de CC/VBUS todavía por elegir. La cantidad podrá crecer al concretar condensadores efectivos, protección y servicio.

## Pilas y encendido

J_BAT positivo → fusible junto al origen del cable → interruptor general → drenador de AO3401A. Fuente del MOSFET a VBAT, puerta y negativo del portapilas a GND_EEG. Esta orientación permite el arranque por el diodo interno. Los dos reguladores y el supervisor reciben VBAT. [AO3401A, pp. 1–2](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) especifica hasta 85 mΩ a VGS de −2,5 V en condiciones de ficha. Como ejemplo, a 0,8 A y 85 mΩ se pierden 68 mV y 54 mW. Comprobar disipación, picos y reconexión con condensadores cargados. El MOSFET no impide corriente de retorno mientras conduce.

Dimensionamiento inicial del fusible: para 800 mA a 3,3 V y 20 mA a 5 V, con eficiencias supuestas de 80 % y 50 % a 4,46 V se estiman 0,785 A de entrada. Estudiar 1,25 A como primera opción. Pendientes curva tiempo-corriente, capacidad de interrupción, temperatura, cableado, contactos, arranque y cortocircuito del portapilas. No se pudo verificar la ficha de la serie Littelfuse 0451. Sin referencia aprobada.

### Supervisor y dos mandos

[TPS3700DDC, pp. 4 y 6](https://www.ti.com/lit/ds/symlink/tps3700.pdf). VDD 5 a VBAT con 100 nF, GND 2 e INB− 4 a masa, OUTB 6 libre. OUTA 1 a RUN, con 10 kΩ al 1 % a VBAT. RUN gobierna simultáneamente EN 3 del [TPS62162, pp. 4–6](https://www.ti.com/lit/ds/symlink/tps62162.pdf) y EN 14 del [TPS630701, pp. 3 y 6](https://www.ti.com/lit/ds/symlink/tps63070.pdf). Evitar condensadores en RUN que lo mantengan por encima de VIN al cortar.

INA+ 3 al centro de 118 kΩ desde VBAT y 10 kΩ a masa, ambos 0,1 %. Desde ese centro, 1 MΩ al 1 % al común de un pulsador conmutado de apertura previa al cierre. En reposo NC a RUN, pulsado NO a VBAT. Al pulsar se reduce el umbral de arranque. Un pulsador que cierre antes de abrir uniría RUN directamente a VBAT contra OUTA. Verificar el tipo y el rebote. A pilas altas basta el interruptor general.

| Estado | Extremos calculados de VBAT |
|---|---:|
| Arranque sin pulsar | 5,074–5,232 V |
| Arranque pulsado | 4,561–4,683 V |
| Corte en reposo | 4,460–4,643 V |
| Corte manteniendo pulsado | mínimo 4,457 V |

[Programa de cálculo](comprobar.py). Barrido de VIT+ 396–404 mV y VIT− 387–400 mV, resistencias, VOL supuesto entre 0 y 250 mV, corriente de entrada ±25 nA y carga neta de RUN en alto ±1,5 µA. Son envolventes de cálculo con datos tomados bajo condiciones distintas. En corte descendente se suma la resistencia de subida a la realimentación. El límite bajo calculado supera 4,3 V en estático, sin incluir transitorios. En bajo, 250 mV deja solo 50 mV hasta 300 mV del EN digital. Medir ambas entradas y la masa del supervisor.

**El circuito puede reencenderse.** Si tras cortar el paquete recupera más de unos 0,43 V en las esquinas estudiadas, podría superar el umbral de subida. Ensayar caídas con resistencia serie variable y pulsador mantenido. El supervisor y la resistencia de RUN siguen consumiendo tras el corte, unos 0,45 mA solo en 10 kΩ a 4,5 V. El apagado de almacenamiento exige abrir el interruptor general. Un paquete de 1,40 + 1,40 + 1,40 + 0,60 V suma 4,80 V y puede arrancar con una celda muy débil. Se debe evaluar esa situación antes de fijar la solución de descarga. No hay medida individual.

## Módulo, tarjeta y señales

[Mapa de los 41 contactos](esp32.csv) para ESP32-S3-WROOM-1-N16R8. [Espressif, tabla 3-1, pp. 11–12](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf). Separar SPI del ADS y SPI de tarjeta mediante matriz GPIO. Dejar libres los GPIO de PSRAM octal y arranque excepto BOOT. Verificar estados de ROM con osciloscopio. [CHIP_PU](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) con 10 kΩ y 1 µF. [SD en SPI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sd_pullup_requirements.html) con cinco resistencias de 10 kΩ a 3V3 en CMD y DAT0–3. Para placa vacía usar UART0 a 3,3 V con BOOT y RESET, útil solo de banco sin electrodos. No conectar el útil al dominio USB del PC durante las pruebas de aislamiento.

**Corrección de las resistencias del búfer.** [SN74LVC244A, p. 7](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf) permite hasta 10 µA de fuga en alta impedancia en la columna hasta 85 °C. Con 100 kΩ serían 1 V, por encima de VIL de 0,66 V a 3,3 V. Usar 39 kΩ al 1 % a masa a ambos lados de las seis líneas de mando y en DOUT y DRDY. Solo la fuga de la salida deshabilitada daría hasta 394 mV. A 3,6 V la carga de cada resistencia sería como máximo 93,3 µA. Medir fugas adicionales y desactivar pulls internos que entren en conflicto. Conectar entradas sobrantes del búfer a masa. OE comunes con 10 kΩ a 3V3.

## ADS1299 y secuencia

[TI ADS1299, pp. 6–7, 10, 27, 35, 61–62 y 70](https://www.ti.com/lit/ds/symlink/ads1299.pdf). Usar reloj interno, CLKSEL 52 por 10 kΩ a DVDD, CLK_EN=0 y CLK 37 libre. DAISY_IN 41 y RESV1 31 directos a DGND. GPIO 42/44/45/46 por 10 kΩ individuales a DGND. Dejar abiertos 27, 29 y 64, SRB1/2, BIASIN y BIASREF externo. La conexión del lazo está en [referencia](referencia.md).

AVDD 19/21/22/56/59 y AVDD1 54 con 1 µF local por pin, retornos a AVSS 20/23/32/57/58 y AVSS1 53, en particular 59 a 58. DVDD 48/50 con 1 µF por pin y DGND 33/49/51. Mantener los desacoplos de grupo y la estrella analógica. VCAP1/2/3/4 en 28/30/55/26 con 100 µF, 1 µF, 1 µF en paralelo con 100 nF y 1 µF respectivamente a AVSS. VREFN 25 a AVSS y VREFP 24 con mínimo efectivo de 10 µF a VREFN.

1. Tras cerrar el interruptor, ambos EN siguen RUN. Los dos PG se leen por separado con 10 kΩ a 3V3. Mantener OE desactivados, entradas del búfer bajas y USB_ATTACH bajo. Los PG solo son indicios. En el peor extremo PG analógico puede subir al 94,5 % de 5 V, es decir 4,725 V antes del filtro. Verificar la tensión real en AVDD y DVDD.
2. En banco, con ambas ramas estables, activar el búfer con señales bajas. Subir CS, PWDN y RESET, mantener START y SCLK bajos. Esperar el mayor de 2^18 ciclos válidos (128 ms a 2,048 MHz) y la llegada de VCAP1 a más de 1,1 V. Medir VCAP1 para definir después la espera del firmware. Pulsar RESET bajo 10 µs y esperar 20 µs antes del primer comando, verificando mínimos de 2 y 18 ciclos. Enviar SDATAC, comprobar identificación y leer de vuelta configuración. Esperar estabilización de referencia y validar con entradas cortocircuitadas antes de adquirir.
3. En parada programada detener escritura y adquisición, desactivar BIAS, bajar señales, PWDN y RESET, liberar OE. Un corte por pilas o interruptor puede omitir todos esos pasos. Añadir 10 kΩ de descarga en 5V_RAW. A 5 V consume 0,5 mA. Con 100 µF totales hipotéticos el RC solo tendría 1 s de constante. Verificar reinicios rápidos con ambas alimentaciones y todo el cableado. Falta asegurar por hardware el comportamiento con una rama ausente.

## Fallos que deben incorporarse al esquema y al trazado

| Fallo | Consecuencia y comprobación |
|---|---|
| Puente de VBAT al primer tramo después de una resistencia | A 6,4 V y retorno ideal pasa hasta 94,21 µA por 68 kΩ al −0,1 %. Un contacto directo al conector evita toda la cadena. Reservar zona exclusiva hasta la segunda resistencia en todas las capas y revisar distancias, tornillos y pistas adyacentes. |
| Protector ESD en corto al retorno local | Quedan dos tramos hasta el electrodo. La cota de 47,11 µA supone 6,4 V entre extremos y retorno ideal. Revisar corrientes agrupadas, incluso las del encapsulado compartido. |
| Referencia activa o BIAS a un raíl | Si se mantienen tres tramos, 5,25 V dan 25,76 µA por trayectoria con retorno ideal. Comprobar selectores puenteados, otras entradas, pérdida de masa y cada combinación de retornos. |
| Convertidor en corto o realimentación abierta | La tensión puede salir de especificación. Un elevador sin realimentación podría superar VBAT. Los cálculos a 6,4 V dejan de acotar ese fallo. Medir primero sobre carga artificial y acotar energía y tensión antes de aceptar la red. |
| Accesorio UART o pantalla une masas | Se evita el aislamiento del USB. Mantener los contactos de servicio internos y verificar todas las rutas externas. |

Los 50 µA son un criterio interno de análisis. El circuito sigue limitado a banco. La selección final de fusible, protección de puerto, estabilidad, secuencia asimétrica y condiciones de fallo quedan abiertas.
