# PinaEEG Simple · conexiones propuestas para revisión de banco

Complemento de [alimentación](alimentacion.md). Valores iniciales para cargas artificiales. El esquema KiCad heredado pertenece a otro diseño. Las cifras de cálculo se reproducen con `python3 hardware/simple/interfaces.py`.

## Rama digital

[TI TPS62162, pp. 4, 6, 14 y 15](https://www.ti.com/lit/ds/symlink/tps62162.pdf). Candidato reductor fijo de 3,3 V y 1 A. VIN (2) a pilas protegidas tras interruptor, 10 µF local, EN (3) a RUN según [integración](integracion.md). U2 TPS62162DSGR en WSON. PGND (1) y AGND (4) a masa EEG. Soldar EP (9) a AGND. FB (5) a AGND. SW (7) a bobina de 2,2 µH, extremo de salida a 3V3 y VOS (6) con pista de medida propia. PG (8) a GPIO21 con 10 kΩ a 3V3. PG queda en alta impedancia al apagar y no basta como permiso de arranque.

Propuesta inicial de capacidad nominal distribuida: 2 × 33 µF en el convertidor, 10 µF en ESP32, 10 µF en DVDD, 10 µF en microSD opcional, más desacoplos cerámicos de 100 nF. Comprobar capacidad efectiva, saturación y trazado. La tabla 2 cubre 2,2 µH con 100 µF nominales. Ensayar el cambio de carga de 400 mA con y sin SD. Si el regulador tarda 10 µs en responder, 47 µF efectivos pierden 85 mV por carga y 82 µF pierden 49 mV, sin ESR ni inductancia. Hipótesis de cálculo.

**Margen abierto.** La precisión PWM de ±3 % exige VIN ≥ VOUT + 1 V. Con pilas a 4,0 V queda fuera de esa condición. El dato de ahorro de energía de −3,5/+4 % se especifica con 22 µF. Conservar como candidato y comprobar la rama completa entre 4,0 y 6,4 V, especialmente cerca de la descarga y al entrar en ráfagas. Objetivo preliminar 3,15–3,50 V medidos en los consumidores, incluyendo picos. Si falla, revisar la fuente o el umbral de apagado.

[Espressif WROOM-1 v1.8, pp. 11 y 27–28](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf). Fuente para el módulo de al menos 500 mA, con pico BLE publicado de 344 mA a +20 dBm. Presupuesto de diseño: 500 mA para el módulo, 250 mA provisionales para SD y 50 mA para el resto digital. Total 800 mA. El consumo de tarjeta depende del modelo. Probar escritura y transmisión simultáneas. Preferir buses separados para SD y ADS1299. A 2 MHz una trama EEG de 216 bits tarda 108 µs y ocupa 10,8 % del periodo a 1000 muestras/s.

Autonomía exploratoria de la versión directa original (recalcular para VPRE según [protección](proteccion.md)) con cuatro AA de 2 Ah, 1,2 V por celda y 80 % de energía utilizable. Con eficiencias supuestas de 85 % digital y 70 % analógica, 10 mA a 5 V y medias digitales de 60/120/200 mA resultan 25,2/14,3/9,1 h. Medir consumos y capacidad útil antes de especificar horas.

## SPI y arranque

[ADS1299 pp. 10, 20, 36, 50 y 70](https://www.ti.com/lit/ds/symlink/ads1299.pdf). A 3,3 V el nivel alto mínimo publicado por Espressif a 25 °C es 2,64 V, justo el mínimo de entrada del ADS. Conservar [SN74LVC244A pp. 6–7](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf) a 3,3 V para SCLK, DIN, CS, START, RESET y PWDN. Con carga estática ≤100 µA por salida y hasta 85 °C da como mínimo 3,1 V a 3,3 V. Margen de 460 mV. Entradas de búfer sin utilizar a masa, salidas libres. DOUT y DRDY directos al ESP32, margen alto de 495 mV a tensión nominal con la carga de ficha de 500 µA. Comprobar temporización y rebotes.

Unir ambos OE activos en bajo, con 10 kΩ a 3V3 y control por GPIO. Proponer 39 kΩ al 1 % a masa en cada una de las seis entradas del ADS tras el búfer. Con salidas desconectadas se pretende mantener PWDN y RESET bajos. Verificar fugas y resistencia interna de cada pin. Configurar primero GPIO, habilitar salidas con señales bajas, esperar alimentaciones estables, salir de apagado, cumplir tPOR y VCAP1 y emitir RESET según figura 76. Pendiente verificar estados durante caída de pilas, reinicio del ESP y pérdida de una rama. El búfer por sí solo no detecta esas averías.

## Ocho canales y tres pares configurables

La figura 18 del ADS muestra que SRB2 cierra una conexión entre INxP y el bus compartido. Un cable auxiliar conectado quedaría unido a REF a través de su protección al activar SRB2. Para evitarlo se propone selección física independiente por canal, con contactos que abren antes de cerrar. Seleccionar solo con equipo apagado. Comprobar resistencia de aislamiento, rebote, ruido por movimiento y fugas de los selectores antes de elegir modelo.

- CH1–CH8 protegidos a IN1N–IN8N. REF protegida a REF_LOCAL. IN4P–IN8P unidos a REF_LOCAL.
- IN1P–IN3P al común de cada selector. Una posición conecta REF_LOCAL y la otra el electrodo auxiliar protegido correspondiente. Mantener SRB1 y los ocho bits SRB2 desactivados. MUX normal. Reservar 47 pF C0G entre P y N junto a cada canal para probar respuesta y acoplamiento por REF.
- El dato bruto es P menos N. Invertir en software para presentar CH menos REF o CH menos auxiliar. Registrar posiciones en los metadatos de adquisición. Con tres pares activos quedan cinco canales de referencia común.
- BIASREF interno próximo a 2,5 V. BIASOUT a su propia cadena de protección. El [modelo de referencia y BIAS](referencia.md) define la primera propuesta de lazo.

## Corriente y ruido

Candidato conservador para banco en cada uno de los 13 conectores: dos resistencias de 68 kΩ al 0,1 % desde el conector, nodo de protección ESD, tercera de 68 kΩ al 0,1 % y circuito interno. Separar físicamente los tramos. Comparar [TPD4E02B04, p. 5](https://www.ti.com/lit/ds/symlink/tpd4e02b04.pdf) montado y ausente. A ±2,5 V se especifican hasta 10 nA. En 136 kΩ podrían producir 1,36 mV de desplazamiento con fuente ideal. Medir deriva, temperatura y fuga cerca de la tensión real. Verificar por ensayo el aguante a impulsos de las dos primeras resistencias.

A 6,4 V con retorno ideal y tolerancia negativa, tres tramos limitan a 31,40 µA y dos a 47,11 µA. Con 3 × 62 kΩ, dos tramos dejarían pasar 51,66 µA. Estos casos son cotas por trayectoria, sin asignar probabilidad ni número de fallos. En un ejercicio extremo, seis ramas a 6,4 V y siete a masa con nodo corporal ideal dan 101,46 µA totales con las trece cadenas intactas. Falta determinar qué combinaciones son físicamente alcanzables, los límites aplicables por condición, los puentes que omiten resistencias y las fugas por USB. El criterio de 50 µA por trayectoria es interno. No se ha acreditado seguridad para personas.

Con dos cadenas de 204 kΩ a 25 °C y banda rectangular 1–70 Hz, sqrt(4 k T × 69 × 408000) = 0,681 µV RMS. El objetivo inicial de 0,5 µV RMS de sistema queda incumplido incluso antes de sumar ADS, contactos y electrodos. Para 0,5 µV solo en resistencias harían falta como máximo 110 kΩ por rama. Conservar el objetivo como referencia y estudiar alternativas antes de fijar la red definitiva. Separar en banco cortocircuito interno, conexión en bornes y simulador de impedancias.

## USB-C de datos con aislamiento en la placa

[ADuM4160 Rev. E pp. 3, 7, 9 y 12](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf). USB Full Speed. Dos dominios eléctricos independientes, sin carga de pilas.

| Dominio | Conexiones propuestas |
|---|---|
| PC | CC1 y CC2 con una resistencia independiente de 5,1 kΩ al 1 % a GND_PC cada una. D+ y D− del receptáculo en ambas orientaciones al protector USBLC6-2SC6 y luego por 24 Ω al 1 % por línea a UD+ (7) y UD− (6). VBUS_PC a pin 1. GND_PC a 2 y 8. VDD1 (3) a PDEN (4) y SPU (5). |
| EEG | GND_EEG a 9 y 15. 3V3 a VDD2 (14), VBUS2 (16) y SPD (13). DD+ (10) por 24 Ω al 1 % a GPIO20, DD− (11) por 24 Ω al 1 % a GPIO19. PIN (12) con R89 de 100 kΩ a 3V3. GPIO9 en drenador abierto permite forzar desconexión. Comprobar el nivel durante ROM y RESET. |
| Desacoplo | 100 nF local de cada alimentación a su masa según figura 5. Mantener carcasa, ESD y VBUS en el lado PC. Comprobar CC, corriente de fuga, distancias, barrera física, cable y accesos de programación. |

[ST USBLC6-2 pp. 1–4](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) y [TI TUSB320 p. 6, resistencia Rd de referencia](https://www.ti.com/lit/ds/symlink/tusb320.pdf). El protector propuesto cubre el par de datos. Queda por cerrar protección de CC y VBUS. Probar arranque con cable puesto, inserción en caliente, desconexión, reinicio y reconexión del host, detección de VBUS por el firmware y recuperación de programación con firmware vacío. El control de PIN por firmware requiere un método de arranque de servicio. Validar aislamiento y fugas del conjunto antes de considerar uso humano.
