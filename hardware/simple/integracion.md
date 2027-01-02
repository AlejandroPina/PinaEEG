# Integración eléctrica de PinaEEG Simple · propuesta para banco

Esta revisión define conexiones para dibujar el esquema. Las comprobaciones son estáticas. [Recuento](recuento.csv) de 186 posiciones previstas sin microSD y 194 con ella. Incluye conectores y una posición para fusible. Excluye pilas, portapilas externo, puntos de cobre, condensador opcional de 15 pF y protecciones adicionales de CC/VBUS todavía por elegir. La cantidad podrá crecer al concretar condensadores efectivos, protección y servicio.

## Pilas y encendido

J_BAT positivo → fusible junto al origen del cable → interruptor general → drenador de AO3401A. Fuente del MOSFET a VBAT, puerta y negativo del portapilas a GND_EEG. Esta orientación permite el arranque por el diodo interno. Los dos reguladores y el supervisor reciben VBAT. [AO3401A, pp. 1–2](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) especifica hasta 85 mΩ a VGS de −2,5 V en condiciones de ficha. Como ejemplo, a 0,8 A y 85 mΩ se pierden 68 mV y 54 mW. Comprobar disipación, picos y reconexión con condensadores cargados. El MOSFET no impide corriente de retorno mientras conduce.

Dimensionamiento inicial del fusible: para 800 mA a 3,3 V y 20 mA a 5 V, con eficiencias supuestas de 80 % y 50 % a 4,46 V se estiman 0,785 A de entrada. Estudiar 1,25 A como primera opción. Pendientes curva tiempo-corriente, capacidad de interrupción, temperatura, cableado, contactos, arranque y cortocircuito del portapilas. No se pudo verificar la ficha de la serie Littelfuse 0451. Sin referencia aprobada.

### Supervisor y dos mandos

Ver [hoja de alimentación y cálculos revisados](proteccion.md). La estimación de 0,785 A anterior usaba 5 V antes del filtro. A 5,32 V, con 20 mA y las mismas eficiencias, se estiman 0,788 A a 4,46 V. Añadir margen para pérdidas e irrupción.

## Módulo, tarjeta y señales

[Mapa de los 41 contactos](esp32.csv) para ESP32-S3-WROOM-1-N16R8. [Espressif, tabla 3-1, pp. 11–12](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf). Separar SPI del ADS y SPI de tarjeta mediante matriz GPIO. Dejar libres los GPIO de PSRAM octal y arranque excepto BOOT. Verificar estados de ROM con osciloscopio. [CHIP_PU](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) con 10 kΩ y 1 µF. [SD en SPI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sd_pullup_requirements.html) con cinco resistencias de 10 kΩ a 3V3 en CMD y DAT0–3. Para placa vacía usar UART0 a 3,3 V con BOOT y RESET, útil solo de banco sin electrodos. No conectar el útil al dominio USB del PC durante las pruebas de aislamiento.

**Corrección de las resistencias del búfer.** [SN74LVC244A, p. 7](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf) permite hasta 10 µA de fuga en alta impedancia en la columna hasta 85 °C. Con 100 kΩ serían 1 V, por encima de VIL de 0,66 V a 3,3 V. Usar 39 kΩ al 1 % a masa a ambos lados de las seis líneas de mando y en DOUT y DRDY. Solo la fuga de la salida deshabilitada daría hasta 394 mV. A 3,6 V la carga de cada resistencia sería como máximo 93,3 µA. Medir fugas adicionales y desactivar pulls internos que entren en conflicto. Conectar entradas sobrantes del búfer a masa. OE comunes con 10 kΩ a 3V3.

## ADS1299 y secuencia

[TI ADS1299, pp. 6–7, 10, 27, 35, 61–62 y 70](https://www.ti.com/lit/ds/symlink/ads1299.pdf). Usar reloj interno, CLKSEL 52 por 10 kΩ a DVDD, CLK_EN=0 y CLK 37 libre. DAISY_IN 41 y RESV1 31 directos a DGND. GPIO 42/44/45/46 por 10 kΩ individuales a DGND. Dejar abiertos 27, 29 y 64, SRB1/2, BIASIN y BIASREF externo. La conexión del lazo está en [referencia](referencia.md).

AVDD 19/21/22/56/59 y AVDD1 54 con 1 µF local por pin, retornos a AVSS 20/23/32/57/58 y AVSS1 53, en particular 59 a 58. DVDD 48/50 con 1 µF por pin y DGND 33/49/51. Mantener los desacoplos de grupo y la estrella analógica. VCAP1/2/3/4 en 28/30/55/26 con 100 µF, 1 µF, 1 µF en paralelo con 100 nF y 1 µF respectivamente a AVSS. VREFN 25 a AVSS y VREFP 24 con mínimo efectivo de 10 µF a VREFN.

1. Tras cerrar el interruptor, los EN de U2, U3 y U4 siguen RUN. Los dos PG se leen por separado con 10 kΩ a 3V3. Mantener OE desactivados, entradas del búfer bajas y GPIO9 en alta impedancia para permitir la conexión USB por R89. Los PG solo son indicios. GPIO14 observa VPRE antes del regulador final, por lo que puede indicar nivel alto con AVDD ausente. Verificar la tensión real en AVDD y DVDD.
2. En banco, con ambas ramas estables, activar el búfer con señales bajas. Subir CS, PWDN y RESET, mantener START y SCLK bajos. Esperar el mayor de 2^18 ciclos válidos (128 ms a 2,048 MHz) y la llegada de VCAP1 a más de 1,1 V. Medir VCAP1 para definir después la espera del firmware. Pulsar RESET bajo 10 µs y esperar 20 µs antes del primer comando, verificando mínimos de 2 y 18 ciclos. Enviar SDATAC, comprobar identificación y leer de vuelta configuración. Esperar estabilización de referencia y validar con entradas cortocircuitadas antes de adquirir.
3. En parada programada detener escritura y adquisición, desactivar BIAS, bajar señales, PWDN y RESET, liberar OE. Un corte por pilas o interruptor puede omitir todos esos pasos. R14 de 4,7 kΩ descarga AVDD. Comprobar la energía remanente en VPRE. Verificar reinicios rápidos con ambas alimentaciones y todo el cableado. Falta asegurar por hardware el comportamiento con una rama ausente.

## Fallos que deben incorporarse al esquema y al trazado

| Fallo | Consecuencia y comprobación |
|---|---|
| Puente de VBAT al primer tramo después de una resistencia | A 6,4 V y retorno ideal pasa hasta 94,21 µA por 68 kΩ al −0,1 %. Un contacto directo al conector evita toda la cadena. Reservar zona exclusiva hasta la segunda resistencia en todas las capas y revisar distancias, tornillos y pistas adyacentes. |
| Protector ESD en corto al retorno local | Quedan dos tramos hasta el electrodo. La cota de 47,11 µA supone 6,4 V entre extremos y retorno ideal. Revisar corrientes agrupadas, incluso las del encapsulado compartido. |
| Referencia activa o BIAS a un raíl | Si se mantienen tres tramos, 5,25 V dan 25,76 µA por trayectoria con retorno ideal. Comprobar selectores puenteados, otras entradas, pérdida de masa y cada combinación de retornos. |
| Convertidor en corto o realimentación abierta | La tensión puede salir de especificación. Un elevador sin realimentación podría superar VBAT. Los cálculos a 6,4 V dejan de acotar ese fallo. Medir primero sobre carga artificial y acotar energía y tensión antes de aceptar la red. |
| Accesorio UART o pantalla une masas | Se evita el aislamiento del USB. Mantener los contactos de servicio internos y verificar todas las rutas externas. |

Los 50 µA son un criterio interno de análisis. El circuito sigue limitado a banco. La selección final de fusible, protección de puerto, estabilidad, secuencia asimétrica y condiciones de fallo quedan abiertas.

## Medición de las cuatro pilas

GPIO2 (pad 38) controla Q3, que baja la puerta de Q2. R91 y R90 mantienen ambos apagados en reposo. GPIO1 (pad 39, ADC1_CH0) recibe la tensión del divisor R92/R93. Ver [Espressif, p. 12](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), [AO3401A, pp. 1–2](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) y [2N7002BK, tabla 2](https://assets.nexperia.com/documents/data-sheet/2N7002BK.pdf).

Con 6,4 V, 33 kΩ y 6,2 kΩ al 0,1 %, el divisor ideal entrega 1,0105–1,0140 V. C58 de 100 nF da 0,522 ms de constante nominal. Activar GPIO2, esperar inicialmente 10 ms, leer con ADC1_CH0 en ATTEN1 calibrado para ese intervalo, multiplicar por 39,2/6,2 y bajar GPIO2. Ensayar con carga y sin ella. Los valores excluyen fugas, caída en los MOSFET y error del ADC. Verificar conducción de Q3 a la tensión real de GPIO2, estado durante ROM y descarga al perder 3V3. Con Q2 abierto la descarga ideal por R93 tarda 0,62 ms por constante de tiempo. Medir inyección en GPIO1 durante esa caída y con Q2 en corto. La función es informativa. El supervisor trabaja por separado.

## Referencia común desconectada

U5 sigue excitando la referencia local aunque se suelte el borne REF. El detector de contacto del ADS puede ver la salida de U5. Marcar como sospechosa una saturación simultánea de canales comunes. Ese indicio también puede deberse a movimiento o BIAS. Para probarlo usar cargas artificiales, abrir REF y comparar los canales comunes con uno bipolar. Registrar falsos negativos y separar el aviso de la detección individual. Comparar C50 vacío y con 15 pF. Queda abierta la detección inequívoca de REF.

[ESP32-S3 v2.2, tabla 5-6](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf). Para ATTEN1, 0–1,1 V y ±6 mV en condiciones de tabla (calibración, 100 nF, 25 °C, Wi-Fi apagado). Equivale a ±38 mV en pilas antes de los errores del divisor. Contrastar con multímetro.

## Ensayo de inserción

Solo banco. Dejar JP1, JP2 y JP3 abiertos, sin electrodos, USB ni tarjeta. Comprobar continuidad con el equipo apagado. Usar fuente limitada en corriente, con retorno local GND_EEG en TP10 o TP13. Colocar los retornos cerca de las sondas en el futuro trazado.

- TP4–TP7 permiten registrar UV, RUN, VPRE y VIN_LDO. TP8 y TP9 miden AVDD y 3V3 antes de JP1 y JP2. Aplicar ahí cargas resistivas y capacitivas equivalentes a las ramas retiradas. Descontar C15, C4, C5 y las cargas que permanecen. Registrar corriente, capacitancia efectiva y forma de la rampa en cada ensayo.
- TP11 y TP12 miden AVDD_ADS y DVDD_ADS. Comprobar que ambos permanecen sin tensión y que no hay inyección por señales, también durante el arranque de ROM. JP3 separa GPIO8 de los dos OE de U8, con R61 a 3V3. No garantiza aislamiento por sí solo. DOUT y DRDY siguen directas al ESP32. Mantener sus GPIO como entradas sin polarización y vigilar estos pines y las salidas de U8 durante las rampas. Si hay alimentación indirecta, parar y aislar esa ruta antes de ensayar fallos.
- Comparar inserción rápida, rampa lenta, reconexión en caliente e interrupciones de 1–2 ms y 0,45–0,7 s. Vigilar arranques espontáneos y picos incluso antes de pulsar. Incluir la inicialización de U1 ([TPS3700, p. 6, nota 2](https://www.ti.com/lit/ds/symlink/tps3700.pdf), hasta 450 µs tras alcanzar 1,8 V). La simulación y el ERC no acreditan el comportamiento al insertar pilas.
- Solo tras validar la fuente, desconectar toda alimentación, verificar descarga, retirar cargas y cerrar los tres puentes antes de la prueba funcional. No alimentar con un solo raíl conectado. Repetir las capturas con la carga real, sin personas.
