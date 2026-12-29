# Revisión del diseño PinaEEG v0.2

## 1. Instrucciones para quien revisa

Actúa como ingeniero electrónico sénior con experiencia en EEG, señales de microvoltios, seguridad eléctrica médica y fabricación de placas. Revisa este diseño **de forma crítica**. No está fabricado ni probado: buscamos errores antes de gastar dinero. No nos interesan los elogios ni un resumen de lo que ya sabemos.

**Archivos del paquete**

1. `PinaEEG_revision.md`: este documento. Incluye **todas las conexiones en texto** (sección 6). Si un dibujo y el texto no coinciden, avisa.
2. `PinaEEG_esquema.pdf`: esquema.
3. `PinaEEG_placa.pdf`: las cuatro capas de cobre y la colocación.
4. `PinaEEG_placa_superior.png` y `PinaEEG_placa_inferior.png`: vistas 3D.

**Reglas**

- Empieza diciendo qué archivos has podido abrir y cuáles no.
- Contrasta los pines y valores con las hojas de datos oficiales. Cita documento y página o tabla. Si no la has consultado, escribe «de memoria, sin verificar».
- No inventes datos, precios, referencias ni cláusulas de normas. Si falta información, pídela.
- Separa los hechos comprobados de tus opiniones.
- No propongas cambiar decisiones ya tomadas (sección 2) salvo que haya un problema serio; en ese caso, explica cuál.
- Responde en español, con lenguaje claro. Quien lo lee no es ingeniero electrónico.

**Preguntas concretas**

1. ¿Hay algún pin mal conectado o sin conectar que deba estarlo? Comprueba uno a uno U2 (ADuM4160), U3 (BQ24074), U4 (TPS63802), U5 (TPS61023), U6 y U7 (TPS7A20), U8 (ADS1299), U9 (ESP32-S3) y PS1 (THM 3-0511WI).
2. ¿Es correcto el uso de SRB2, INxP/INxN y BIAS para mezclar canales monopolares y bipolares? ¿BIASREF interno, R41 y C50 dan un lazo BIAS estable con 120 kΩ en serie con el electrodo?
3. ¿Son correctos los cálculos de corriente de fallo de la sección 4? ¿Falta alguna avería simple relevante?
4. ¿La barrera de aislamiento es coherente (8 mm, ADuM4160BRIZ, THM 3-0511WI)? ¿Algo la puentea?
5. ¿Secuencia de encendido, niveles lógicos y desacoplos del ADS1299 correctos? ¿Es adecuado C51 (100 µF, X5R, 6,3 V) en VCAP1?
6. **La más importante en esta vuelta.** ¿Valores de cargador, elevador y reductor-elevador correctos? Revisa la simulación de U4 y U5 (sección 5): ¿es sólida la conclusión de que U5 pasa de 5,5 V con poca carga? ¿Es correcto el cambio propuesto (C18 pasa a 3 × 22 µF, R16 a 6,04 kΩ y FB1 a 2,2 Ω)? ¿Hay una solución mejor o algún efecto negativo sobre U6, U7 o el ADS1299?
7. ¿Qué ruido de los convertidores, del ESP32-S3 o de la división de masas puede llegar al EEG? ¿Es mejor un plano de masa único que uno partido y unido en NT1?
8. ¿La protección ESD (TPD4E05U06) sirve aquí? Valora su fuga en potenciales lentos y que los electrodos pueden ser negativos respecto a masa.
9. ¿Algún problema de fabricación, montaje, antena o temperatura?
10. ¿Qué medirías primero en el prototipo, sin conectar a ninguna persona?

**Formato de respuesta**

Primero, un veredicto: «fabricar», «fabricar tras corregir» o «no fabricar». Después esta tabla, de más a menos grave:

| N.º | Gravedad (crítica, alta, media, baja) | Pieza o red | Problema | Prueba (hoja de datos y página, cálculo) | Cambio propuesto | Confianza (0 a 100 %) |
|---|---|---|---|---|---|---|

Termina con: respuestas breves a las 10 preguntas, lo que no has podido comprobar y los tres cambios que harías primero.

## Cambios desde la v0.1

- Electrodos y REF de 4,99 a 62 kΩ, BIAS de 107 a 120 kΩ y condensador diferencial de 470 a 47 pF.
- C50 de 1,5 a 47 nF, por estabilidad de BIAS.
- USB del ESP32 en paralelo y lejos de los convertidores; masa digital bajo el lado digital del ADS1299.
- Q1 y R71: el USB solo se anuncia con el equipo encendido y USB presente.
- U10 (SN74LVC244A), alimentado por ADS_DVDD: aísla las señales de control con el ADS1299 apagado.
- Elevador a 5,33 V con resistencias del 0,1 %.
- Corriente de entrada del cargador corregida: 324 mA típicos.

Busca sobre todo errores introducidos por estos cambios.

**Cambio propuesto y todavía NO aplicado** en el esquema, la placa ni las conexiones de este paquete: el de U5 descrito en la sección 5.

## 2. Decisiones ya tomadas

- Uso no clínico: investigación y neurofeedback. Se diseña sin cerrar la puerta a una certificación futura. Equipo de mesa.
- 8 canales con ADS1299; 2 bipolares montados y otros 2 preparados. Acoplamiento en continua.
- Bluetooth como vía principal y USB con datos y alimentación aislados dentro del equipo.
- ESP32-S3, microSD, batería LiPo y conectores *touchproof* de 1,5 mm.
- Protección por resistencias: 62 kΩ por electrodo y 120 kΩ en BIAS. Límites conocidos en la sección 4. Prototipo solo de banco, sin personas.
- Placa entregada totalmente montada, con un coste orientativo de 300 a 400 €.
- El firmware no existe todavía.

## 3. Arquitectura, piezas y placa


### Arquitectura de PinaEEG

**Aprobado:** aislamiento integrado de datos y alimentación (opción A). El resto es propuesta y nada está probado. Componentes en `componentes.md` y esquema en `hardware/`.

#### 1. Bloques

```text
      LADO EXTERNO       ║               LADO PACIENTE
                         ║
            ┌─ datos ─ [aislador USB] ─── ESP32-S3 ─── BLE
  USB-C ────┤            ║                 │    │
            └─ 5 V ── [DC/DC aislado]      │    └── microSD
                         ║     │           │
                         ║  cargador      SPI
                         ║     │           │
                         ║   LiPo ──┬── 3,3 V digital
                         ║          └── elevador → LDO → 5 V analógico
                         ║                 │
                         ║              ADS1299 ── protección y RC ── 12 touchproof (+2)
```

#### 2. Una sola barrera de aislamiento

Un USB-C no permite saber si al otro lado hay una powerbank, un PC o un cargador de pared. Una powerbank tampoco es segura si a su vez está enchufada. Por eso se propone aislar **datos y alimentación** dentro del equipo.

| Opción | A favor | En contra |
|---|---|---|
| **A. Datos y alimentación aislados (aprobada)** | Un solo USB-C para cargar, usar powerbank, programar y capturar; no depende de accesorios | Más coste; el DC/DC mete ruido que hay que filtrar |
| B. USB sin aislar, captura bloqueada al conectarlo | Más barato | Sin powerbank ni captura por USB; el bloqueo no protege si los electrodos siguen puestos |
| C. Aislador externo | Placa más sencilla | La seguridad depende de que el usuario lo ponga |

Condiciones de la opción A:

- Ningún cobre, blindaje, tornillo ni conector cruza la barrera.
- Aislador USB válido para *full speed* (12 Mbit/s), la velocidad del ESP32-S3.
- Aislador y DC/DC con aislamiento reforzado apto para uso médico (2 MOPP), para no rehacer la placa si se busca certificación.
- La microSD y la batería quedan en el lado paciente y no son accesibles durante el uso.

#### 3. Alimentación

- Analógico: el ADS1299 necesita de 4,75 a 5,25 V. El elevador debe dar más de 5 V para que el LDO posterior pueda regular.
- Digital: 3,3 V en todo el rango de la LiPo, con margen para los picos de radio. El ADS1299 tiene su propio 3,3 V.
- Las masas analógica y digital se unen en un solo punto (NT1).
- Autonomía: 8 h. Con un consumo **supuesto** de 150 mA son 1200 mAh; se propone una celda de 2500 a 3000 mAh. Hay que medir el consumo real.

#### 4. Entradas

- 12 *touchproof* montados: 8 canales, referencia, masa (BIAS) y 2 segundos polos. Hueco para otros 2.
- Referencia común por SRB2, que se activa canal a canal y permite mezclar canales monopolares y bipolares. SRB1 no sirve: se conecta a todos a la vez.
- SRB2 se conecta al polo positivo (INxP): el electrodo activo va a INxN y el segundo polo a INxP. Ver `componentes.md`.
- Resistencia serie en cada electrodo, incluido BIAS, calculada para limitar la corriente en caso de fallo.
- Sin filtro paso alto en la placa, para conservar los potenciales lentos.

#### 5. Datos

- El ADS1299 y la microSD usan buses separados, para que una escritura lenta no haga perder muestras.
- La sesión se graba en la microSD a la vez que se envía por BLE.
- Cada muestra lleva contador y marca de tiempo; cada paquete, CRC.
- WiFi apagado durante la captura.

#### 6. Por decidir

1. Puntos pendientes de `componentes.md` y `hardware/README.md`. El principal es la corriente de fallo en los electrodos.

### Selección de componentes

**Lista para presupuesto (v0.2).** Precios y existencias consultados el 29/12/2026; hay que confirmarlos antes de comprar. Detalle completo en el presupuesto.

#### 1. Componentes principales

| Función | Referencia | Motivo | USD aprox. por placa |
|---|---|---|---|
| ADC EEG | TI ADS1299IPAGR (LCSC C476817) | 8 canales de 24 bits, 0,14 µVrms a 250 SPS y ganancia 24 | 59,6 |
| Microcontrolador | Espressif ESP32-S3-WROOM-1-N16R8 (LCSC C2913202) | BLE y USB propio; 8 MB de PSRAM como búfer para la microSD | 5,4 |
| Aislador USB | Analog Devices ADuM4160**BRIZ** (LCSC C660968) | *Full speed* 12 Mbit/s, 5000 Vrms, 2 MOPP hasta 276 Vrms, 8,7 mm de separación | 12,5 |
| DC/DC aislado | Traco THM 3-0511WI | 5 V a 5 V, 3 W, 2 × MOPP, fuga máx. 2 µA, 17 pF máx. | 46,8 |
| Cargador | TI BQ24074RGTR (LCSC C54313) | Alimenta el equipo y carga la LiPo a la vez | 2,0 |
| Medida de batería | Divisor de 2 × 1 MΩ al ADC del ESP32-S3 | Nivel aproximado, sin chip dedicado | 0,1 |
| 3,3 V digital | TI TPS63802DLAR (LCSC C2845237) | Reductor-elevador: mantiene 3,3 V en todo el rango de la LiPo | 0,9 |
| Elevador analógico | TI TPS61023DRLR (LCSC C919459) | Ajustable; se fija a 5,33 V | 0,2 |
| LDO de 5 V | TI TPS7A2050PDQNR (LCSC C2866499) | Bajo ruido; caída máx. 0,14 V; entrada máx. 6 V | 0,3 |
| LDO de 3,3 V del ADS1299 | TI TPS7A2033PDBVR (LCSC C2862740) | Separa el ADS1299 de los picos de la radio | 0,2 |
| Búfer de control | TI SN74LVC244APWR (LCSC C7668) | Desconecta las señales del ADS1299 cuando está apagado | 0,3 |
| Protección ESD de electrodos (4) | TI TPD4E05U06DQAR (LCSC C138714) | Baja capacidad; fuga por valorar | 0,3 |
| Electrodos (12) | P1 Technologies 36619 | *Touchproof* de 1,5 mm: rojo activos, azul segundo polo, negro REF, verde BIAS | 63,3 |
| Resto | Pasivos, USB-C, microSD, botones y conectores | Ver la lista de materiales | 7 |
| **Total de componentes** | | | **≈ 199** |

No incluye PCB, montaje, portes, IVA, aduanas, batería, caja, cables ni electrodos. La batería será una LiPo de 2500 a 3000 mAh con protección propia.

**Avisos**

- El aislador previsto al principio, TI ISOUSB111DWR, estaba agotado en TI y DigiKey. Encaja en la misma placa: basta con poner R65 a R68 de 0 Ω.
- La versión ADuM4160**BRWZ** es más fácil de conseguir, pero su separación es de 7,8 mm, por debajo de los 8 mm exigidos.
- El regulador de 5 V pasa al encapsulado X2SON de 1 × 1 mm, porque el SOT-23 estaba agotado.
- El *touchproof* 36619 no admite soldadura por ola, según su plano: se suelda a mano. El 41828 sí la admite y encaja en la misma huella, pero no se ha localizado con existencias.
- El DC/DC y los conectores no se han localizado en LCSC. Hay que preguntar al montador si los compra él o se le envían.
- Usar piezas certificadas no certifica el equipo.

#### 2. Cableado de electrodos (verificado en el datasheet)

La figura 18 del [datasheet del ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf) muestra que SRB2 se conecta a **INxP**, canal a canal, y SRB1 a la entrada negativa de todos los canales. Por tanto:

| Señal | Pin |
|---|---|
| Electrodo activo de los canales 1 a 8 | INxN |
| Segundo polo de los canales 1 y 2 (montado), 3 y 4 (preparado), 5 a 8 (puntos internos) | INxP |
| Referencia común | SRB2 |
| Masa activa | BIASOUT, con resistencia limitadora |

- Monopolar: SRB2 cerrado en ese canal. Bipolar: SRB2 abierto.
- El ADC mide referencia menos electrodo, así que el software debe **invertir el signo**.
- En modo monopolar, el segundo polo de ese canal debe quedar **sin conectar**: SRB2 lo uniría a la referencia de todos los canales. El programa debe avisarlo.
- Canales 3 a 8: la resistencia serie del segundo polo se coloca junto al ADC y **no se monta**. Así la pista vacía no actúa como antena sobre la referencia. Para activar el canal hay que montar la resistencia y el conector.
- Los segundos polos sin *touchproof* no deben ser accesibles desde fuera de la caja.

#### 3. Frecuencias de muestreo

| Vía | Frecuencias | Caudal EEG |
|---|---|---|
| BLE | 250, 500 y 1000 Hz | hasta 24 kB/s |
| USB, modo Pina | 250 a 4000 Hz | hasta 96 kB/s |
| USB, por probar | 8000 y 16000 Hz (máximo del ADS1299) | 192 y 384 kB/s |

Son 8 canales × 3 bytes, sin contar cabeceras. A más frecuencia, más ruido y más datos: 250 o 500 Hz bastan para neurofeedback.

#### 4. Balance de potencia por USB

El DC/DC entrega 5 V y 600 mA, pero la entrada del cargador se limita a unos 324 mA para no pasar de los 500 mA de un puerto USB normal. Con 150 mA **supuestos** para el equipo, quedan unos 190 mA para cargar mientras se usa: una celda de 2500 mAh tardaría más de 13 horas y el temporizador del cargador podría cortar antes. Con el equipo apagado, unas 8 horas. Lo práctico es cargar con el equipo apagado.

#### 5. Por cerrar

1. Fuga de la protección ESD y su efecto en potenciales lentos.
2. Resistencias serie según la corriente de fallo admisible.
3. Consumo real y ruido de los convertidores junto al ADS1299.
4. Oferta real de fabricación; la actual es una estimación.

### Hardware de PinaEEG

Proyecto para **KiCad 10**: abrir `PinaEEG.kicad_pro`. Borrador v0.2: esquema y placa completos, sin revisar por un tercero ni fabricar.

| Hoja | Contenido |
|---|---|
| `alimentacion` | USB-C, aislador de datos, DC/DC aislado, cargador, 3,3 V digital y 5 V analógico |
| `entradas_ads1299` | Conectores, protección, filtros, referencia, BIAS y ADS1299 |
| `esp32_microsd` | ESP32-S3, microSD, botones y conectores internos |

#### Cómo se genera

El esquema sale de `herramientas/generar_esquema.py`. **Los cambios hechos a mano en KiCad se pierden al regenerar**: por ahora hay que cambiar el script. Antes de fabricar se congelarán los scripts y mandará KiCad.

`herramientas/construir.sh` regenera todo y se detiene si falla alguna comprobación:

- Ningún pin sin asignar ni red con un solo pin.
- ERC de KiCad sin errores ni avisos.
- Solo U2 y PS1 cruzan la barrera de aislamiento.
- Los 16 caminos de electrodo a ADC llegan al pin correcto.

`herramientas/revisar_masas.py` comprueba en la placa que cada señal corre sobre su propia masa, algo que el DRC de KiCad no mira. Falla si no se cumple.

Esto comprueba conexiones, **no** que el circuito funcione: faltan revisión, prototipo y medidas.

#### Valores calculados

| Punto | Cálculo | Resultado |
|---|---|---|
| 3,3 V | 0,5 V × (1 + 511k/91k) | 3,31 V |
| Elevador | 0,595 V × (1 + 47k/5,9k) | 5,33 V (5,19 a 5,48 V). **Con poca carga sube más: picos simulados de 5,62 V.** Corrección propuesta y sin aplicar en `calculos/simulacion` |
| Entrada del cargador | 1525/4,7k | 324 mA típ. |
| Carga máxima | 890/2,2k | 405 mA |
| Fin de carga | 0,03 × 3k/2,2k | 41 mA |
| Tiempo máximo de carga | 10 × 48 × 68 s | 9,1 h |
| Filtro de cada canal | 1/(2π × 2 × 62k × 47 pF) | 27 kHz |
| Corriente de fallo por BIAS | 5,25 V/(120k − 1 %) | 44,2 µA |
| Corriente de fallo entre dos electrodos | 5,25 V/(2 × 62k − 1 %) | 42,8 µA |

La entrada del cargador se limita a unos 324 mA para que, con las pérdidas del DC/DC, el equipo no pase de los 500 mA de un puerto USB normal (estimado: 410 mA).

#### Placa

- 146 × 90 mm, 4 capas: señales, masa, alimentación y señales. Todas las piezas van en la cara superior.
- Barrera de 8,1 mm sin cobre en ninguna capa. Una regla del DRC exige 8 mm entre ambos lados, y se ha comprobado que salta al incumplirla.
- El aislador USB (ADuM4160BRIZ o ISOUSB111DWR) usa la huella de alto aislamiento de TI: la normal deja solo 7,3 mm.
- Masa analógica y digital separadas y unidas en NT1. La masa digital entra bajo el lado digital del ADS1299, y sus señales no cruzan la parte analógica.
- Los conectores quedan en este orden, de izquierda a derecha: BIAS, CH8 a CH5, CH4, CH4+, CH3, CH3+, CH2, CH2+, CH1, CH1+ y REF. Es el orden de los pines del ADS1299 y evita cruces.

`herramientas/trazar.sh` coloca y traza la placa con Freerouting 2.6.0, e importa el resultado. **Sobrescribe la placa.** Resultado del DRC: 0 errores, 0 conexiones pendientes y 4 avisos de serigrafía sin efecto eléctrico.

#### Fabricación

`herramientas/fabricacion.sh` genera en `fabricacion/` los Gerbers, la lista y las posiciones para el montador, y el presupuesto. Las referencias de compra están en `herramientas/piezas.csv`. **Son para pedir oferta, no para fabricar todavía.**

`herramientas/paquete_revision.py` crea el dossier de revisión.

#### Condiciones para el firmware

- El ADS1299 arranca apagado. `AN_EN` enciende la parte analógica.
- U10 desconecta las señales de control cuando el ADS1299 está apagado. No activar resistencias internas en MISO ni DRDY.
- Activar la referencia interna de BIAS (`BIASREF_INT = 1`): el pin BIASREF está sin conectar.
- Cada canal que participe en BIAS debe sumar sus dos entradas (BIAS_SENSP y BIAS_SENSN). Con electrodos muy malos, usar menos canales (ver `estabilidad_bias.py`).
- Apagar `AN_EN` si el ADS1299 deja de responder o los canales se saturan de forma anómala.
- Medir impedancia solo con 6 nA, y releer el registro para comprobarlo.
- Activar el USB del ESP32 solo si `~PGOOD` indica que hay tensión USB.
- Q1 anuncia el USB solo si el equipo está encendido y llega tensión por USB.
- IO35, IO36 e IO37 quedan libres: los usa la PSRAM del módulo.

#### Huellas propias

Dibujadas a partir de los planos de fabricante; hay que contrastarlas con piezas reales antes de fabricar: Traco THM 3WI, P1 Technologies 36619, TI DLA0010A (TPS63802) y TI DW0016B de alto aislamiento (U2). El RI-16-2 del ADuM4160BRIZ (10,05 a 10,55 mm entre puntas) encaja, según el [plano de Analog Devices](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM2280_2281_2285_2286.pdf).

#### Huellas de KiCad contrastadas

Comparadas con el plano del fabricante (patillas y medidas de soldadura). `herramientas/revisar_conectores.py` comprueba además en la placa las zonas sin pistas de J3, el borde de J1 y la antena de U9; si falla, no se generan los archivos de fabricación. No sustituye a probar con las piezas en la mano.

| Pieza | Documento | Resultado |
|---|---|---|
| U9, ESP32-S3-WROOM-1 | [Espressif v1.8](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), tabla 3-1 y fig. 11-1 | Coincide; 15 mm libres a la izquierda de la antena y borde de placa a la derecha |
| J1, GCT USB4105 | [Plano rev. B4](https://gct.co/files/drawings/usb4105.pdf) | Coincide; anclajes a 2,65 mm del borde (plano: 2,60) |
| J3, Hirose DM3AT-SF-PEJM5 | [Catálogo DM3](https://www.tme.com/Document/a83c224b06f959fbd72ccb08c9fbc272/DM3.pdf), p. 3 | Coincide; `SD_DET` baja a 0 con tarjeta |
| Q1, AO3401A | [AOS rev. 3.1](https://aosmd.com/sites/default/files/res/data_sheets/AO3401A.pdf), p. 1 | Patillas G, S y D correctas |

#### Pendiente antes de fabricar

1. **Revisión por una persona con experiencia en EEG o electrónica médica.** El trazado es automático: conviene mirar los convertidores (U4 y U5) y las entradas.
2. **Avería interna del ADS1299:** con 62 kΩ, unos 43 µA si fallan dos patillas, pero hasta 78 µA por electrodo si fallan muchas. Ver `docs/seguridad_electrodos.md`.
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

## 4. Corriente de fallo en los electrodos

### Corriente de fallo en los electrodos

**Opción B aplicada en la v0.2, con 62 kΩ por electrodo y 120 kΩ en BIAS.** La v0.1 usaba la opción A. El corte automático adicional depende del firmware, que aún no existe. Son cálculos, no medidas: `proteccion_electrodos.py`.

#### Objetivo

Que ninguna avería simple haga pasar más de **50 µA** en continua por la persona. Es el límite de primer fallo que se atribuye a IEC 60601-1; hay que confirmarlo en la norma, que es de pago. En uso normal el límite atribuido es de 10 µA.

La corriente entra por un electrodo y sale por otro, así que siempre atraviesa dos resistencias.

#### Averías consideradas

- **F1:** una entrada del ADC queda a 5 V. La corriente vuelve por BIAS.
- **F2:** un protector ESD queda en corto a masa. BIAS sube hasta 5 V intentando compensarlo, y su resistencia es la única que limita.
- **F3:** el ADC se avería por dentro y deja un electrodo a 5 V y otro a 0 V.

#### Opciones

Ruido en µVrms de 0 a 65 Hz, con ADC y las dos resistencias. El rechazo de red es a 50 Hz, sin equilibrar capacidades ni contar la ayuda de BIAS.

| Opción | Electrodos y REF | BIAS | F1 | F2 | F3 | Ruido | Rechazo |
|---|---|---|---|---|---|---|---|
| Diseño inicial | 4,99 kΩ | 10 kΩ | 354 µA | 530 µA | 531 µA | 0,17 | 73 dB |
| **A. Resistencia en BIAS** | 4,99 kΩ | 107 kΩ | 47 µA | 50 µA | **531 µA** | 0,17 | 73 dB |
| B. Repartida | 53,6 kΩ | 107 kΩ | 33 µA | 50 µA | 49 µA | 0,37 | 53 dB |
| **B+. Aplicada en v0.2** | 62 kΩ | 120 kΩ | 29 µA | 44 µA | 43 µA | 0,39 | 51 dB |
| C. 100 kΩ en todos | 100 kΩ | 107 kΩ | 26 µA | 50 µA | 27 µA | 0,49 | 47 dB |
| D. Cumplir 10 µA incluso averiado | 267 kΩ | 536 kΩ | 7 µA | 10 µA | 10 µA | 0,77 | 39 dB |

Descartadas: condensadores en serie (eliminan los potenciales lentos) y limitadores con transistores (demasiada dispersión a 50 µA).

El rechazo empeora porque la referencia común alimenta 8 entradas y cada canal solo una. Se supone la capacidad típica de 20 pF por entrada, sin tolerancia publicada, así que hay que medirlo.

#### Decisión actual (v0.2)

1. **62 kΩ en cada electrodo y en REF, 120 kΩ en BIAS.** F1, F2 y F3 quedan bajo 45 µA en el cálculo, sin contar con el firmware.
2. **Límite de esa cifra:** F3 supone que fallan solo dos patillas. Si el ADC se avería en muchas a la vez, el cálculo da hasta 78 µA por un electrodo y hasta 246 µA en total por el cuerpo. Con 100 kΩ serían 49 y 157 µA. Un laboratorio debe decir qué caso y qué corriente cuentan. **Es uno de los motivos por los que este prototipo no se conecta a personas.**
3. **Medida de impedancia:** un error de firmware podría pedir 24 µA por canal, y con SRB2 las corrientes se suman en REF. Hay que bloquear 6 y 24 µA, y releer el registro. Sin resolver por hardware.
4. Coste: algo más de ruido y unos 20 dB menos de rechazo de red. Hay que medirlo; C41 a C49 permiten equilibrar.
5. Una fuga de 10 nA en un protector ESD desplaza la medida hasta 0,6 mV. Solo importa si varía durante los potenciales lentos.
6. **BIAS:** C50 pasa de 1,5 a 47 nF. En el peor uso previsto con 8 canales, el modelo da 49° a 58° de margen; con 10 nF daba 23° a 29°. A cambio, BIAS ayuda menos a 50 Hz: 13 a 15 dB. Con electrodos de 200 kΩ y cables largos baja a unos 21°. Modelo: `estabilidad_bias.py`.
7. Dos averías a la vez no están cubiertas.

#### Decisión anterior (v0.1)

1. **Montar la opción A.** Cubre F1 y F2 sin añadir ruido a la señal.
2. **Reducir el riesgo de F3 con un corte automático:** si el ADC deja de responder o los canales se saturan de forma anómala, el ESP32-S3 apaga la alimentación analógica (`AN_EN`). Reduce la duración del fallo, pero no limita la corriente ni equivale a cumplir la norma.
3. **Mantener la misma placa para A y B.** Solo cambian valores. Si un laboratorio exige cubrir F3, se monta B.
4. **Cambiar los condensadores a masa por uno diferencial** entre INxN e INxP en los 8 canales, como aconseja el datasheet: 470 pF en A y 47 pF en B (corte a 32-34 kHz). Con B, los 1 nF iniciales mezclarían en torno a un 3 % entre canales a 100 Hz.
5. Prever un condensador a masa por canal, sin montar, para equilibrar la referencia tras medir.
6. En el firmware, limitar la corriente de medida de impedancia a 6 nA; el ADS1299 permite hasta 24 µA.

El margen de F2 es mínimo: 49,6 µA. Puede convenir subir BIAS a 120 kΩ tras comprobar su estabilidad.

#### Precedente

En el [foro de TI](https://e2e.ti.com/support/data-converters-group/data-converters/f/data-converters-forum/934759/ads1299-60601-certification-using-ads1299), otro diseñador con ADS1299 usaba 51 kΩ para quedar bajo 50 µA y advertía de que un laboratorio podría exigir 10 µA, con unos 250 kΩ y mucho más ruido. TI no recomienda valores: remite al laboratorio de ensayo.

## 5. Simulación de los convertidores

### Simulación de los convertidores (U4 y U5)

**Conclusión:** U4 (3,3 V) se comporta bien. U5 (5,33 V) es estable, pero con poca carga pasa de los 5,5 V recomendados. **Hay un cambio propuesto que todavía no está aplicado en el esquema ni en la placa.**

Es una simulación, no una medida: hay que confirmarla en el prototipo con osciloscopio.

#### U5, elevador de 5,33 V (TPS61023)

Con 10 mA (consumo supuesto), el chip trabaja a ráfagas y su salida sube por encima del valor calculado.

| Batería 3,7 V, condensadores en el peor caso | Diseño actual | Cambio propuesto | Límite |
|---|---|---|---|
| Tensión con 10 mA (mín. / máx.) | 5,43 / **5,62 V** | 5,32 / 5,40 V | 5,5 V recomendado; 7 V absoluto |
| Rizado en la salida de U5 | 193 mVpp | 79 mVpp | |
| Rizado a la entrada de U6 | 233 mVpp | 56 mVpp | |

**Cambio propuesto**

1. C18: de un condensador de 22 µF a tres iguales en paralelo.
2. R16: de 5,9 a 6,04 kΩ (0,1 %).
3. FB1: de ferrita de 600 Ω a 100 MHz a resistencia de 2,2 Ω. La ferrita y C19 resuenan cerca de 80 kHz, justo donde caen las ráfagas. La caída de tensión con 10 mA es de 22 mV.

Con la versión propuesta y baterías de 3,3, 3,7 y 4,4 V:

- Arranque: llega al 95 % entre 0,47 y 0,70 ms después de encender, con un pico de 5,40 V y hasta 1,93 A de entrada.
- Salto de 10 a 60 mA: entre 5,31 y 5,40 V.
- Salto de 10 a 310 mA (exagerado, para forzar el lazo): baja a 5,27 V y no oscila de forma creciente.

**Tolerancias:** sumando el margen de la referencia y de las resistencias, el mínimo sería de 5,13 V y el pico máximo de 5,50 V, justo en el límite. El máximo de la referencia con poca carga (616 mV) es supuesto: TI no lo publica. En el extremo bajo, U6 se queda con muy poco margen sobre 5,0 V y filtraría peor.

**Ruido hacia el ADS1299:** 56 mVpp entre unos 27 y 37 kHz, filtrados por U6 con unos 75 dB, dan unos 10 µVpp en +5VA. Es una estimación, no una simulación, y el dato de 75 dB está medido con más margen de tensión del que hay aquí.

#### U4, reductor-elevador de 3,3 V (TPS63802)

PWM forzado, 60 mA de base y salto brusco de 400 mA, similar o mayor que un pico de radio. Solo se cuentan C15 y C16 en el peor caso, salvo donde se indica.

| Batería | Mínimo en el salto | Recuperación a ±10 mV | Máximo al quitarlo | Pico en el arranque |
|---|---|---|---|---|
| 3,2 V | 3,25 V | unos 25 µs * | 3,39 V | 3,37 V |
| 3,4 V | 3,25 V | unos 45 µs * | 3,39 V | 3,37 V |
| 3,7 V | 3,24 V | 30 µs | 3,38 V | 3,38 V |
| 4,4 V | 3,24 V | 31 µs | 3,38 V | 3,42 V |
| 3,7 V, sumando C67 y C69 | 3,25 V | 47 µs | 3,36 V | 3,45 V |

\* Ensayo más corto: el salto llega justo al acabar el arranque y dura 45 µs, así que la recuperación es orientativa.

Todo queda dentro del margen del ESP32-S3 (3,0 a 3,6 V).

La oscilación tras el salto es de un solo rebote de unos 10 mV y se apaga: no hay señales de inestabilidad.

#### Hasta dónde fiarse

- **Contraste con la hoja de datos de U5** (SLVSF14B, figuras 8-4 y 8-7, leídas a ojo). Salto de 0,8 a 1,5 A: TI mide una caída de unos 300 mV y unos 40 µs de recuperación; la simulación, unos 200 mV (con 30 µF efectivos supuestos) y el mismo tiempo. Con 50 mA, TI mide ráfagas de 3 pulsos y 95 mVpp; la simulación da ráfagas de 5 pulsos. Por eso el rizado simulado es **probablemente pesimista**, pero la propia figura muestra picos un 3 % por encima de la tensión nominal: el problema no es del simulador.
- **U4 no se ha contrastado con figuras de TI**, solo con su tensión y su retardo de arranque.
- El rizado de U5 depende de detalles del modelo: cambiando sus diodos internos, en el circuito propuesto baja de 56 a 16 mVpp a la entrada de U6. Las comprobaciones de ajuste numérico (`cshunt`) coinciden en unos pocos milivoltios.
- Los modelos no incluyen la temperatura. Tampoco se han simulado las pistas de la placa, el apagado, los cortocircuitos ni el paso de batería a USB.
- Los valores de inductancia y resistencia de la ferrita son supuestos.

#### Repetirla

Los modelos son de Texas Instruments y no se incluyen aquí: [TPS61023](https://www.ti.com/lit/zip/SLVMD68) y [TPS63802](https://www.ti.com/lit/zip/SLVMCX1). Hace falta KiCad 10, que trae ngspice.

```powershell
python adapta.py TPS61023_TRANS.LIB u5.lib
python adapta.py TPS63802_TRANS.LIB u4.lib
python casos.py
python lanza.py 8 prop_37.cir u4_37.cir
```

`adapta.py` corrige cuatro diferencias entre PSpice y ngspice: `10A` (ngspice lo lee como 10⁻¹⁷), `^` como «o exclusivo», `LIMIT` con los topes invertidos y un bucle lógico sin retardo. Los casos de U4 tardan más de media hora.

## 6. Conexiones completas

Generadas a partir del esquema de KiCad. Formato: pin/función → red. GND_USB es la masa del lado externo; GND y GNDA, las del lado de la persona.

### 6.1 Circuitos integrados, conectores y otros

**D1** — TPD4E05U06DQA, TPD4E05U06DQAR, USON-10_2.5x1.0mm_P0.5mm  
1/D1+ → E_BIAS; 2/D1- → E8N; 3/GND → GNDA; 4/D2+ → E7N; 5/D2- → E6N; 6/NC → (sin conectar); 7/NC → (sin conectar); 8/GND → GNDA; 9/NC → (sin conectar); 10/NC → (sin conectar)

**D2** — TPD4E05U06DQA, TPD4E05U06DQAR, USON-10_2.5x1.0mm_P0.5mm  
1/D1+ → E5N; 2/D1- → E4N; 3/GND → GNDA; 4/D2+ → E4P; 5/D2- → E3N; 6/NC → (sin conectar); 7/NC → (sin conectar); 8/GND → GNDA; 9/NC → (sin conectar); 10/NC → (sin conectar)

**D3** — TPD4E05U06DQA, TPD4E05U06DQAR, USON-10_2.5x1.0mm_P0.5mm  
1/D1+ → E3P; 2/D1- → E2N; 3/GND → GNDA; 4/D2+ → E2P; 5/D2- → E1N; 6/NC → (sin conectar); 7/NC → (sin conectar); 8/GND → GNDA; 9/NC → (sin conectar); 10/NC → (sin conectar)

**D4** — TPD4E05U06DQA, TPD4E05U06DQAR, USON-10_2.5x1.0mm_P0.5mm  
1/D1+ → E1P; 2/D1- → E_REF; 3/GND → GNDA; 4/D2+ → (sin conectar); 5/D2- → (sin conectar); 6/NC → (sin conectar); 7/NC → (sin conectar); 8/GND → GNDA; 9/NC → (sin conectar); 10/NC → (sin conectar)

**J1** — USB-C, USB4105-GF-A, USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal  
A1/GND → GND_USB; A4/VBUS → VBUS_IN; A5/CC1 → CC1; A6/D+ → USB_DP; A7/D- → USB_DN; A8/SBU1 → (sin conectar); A9/VBUS → VBUS_IN; B1/GND → GND_USB; B4/VBUS → VBUS_IN; B5/CC2 → CC2; B6/D+ → USB_DP; B7/D- → USB_DN; B8/SBU2 → (sin conectar); B9/VBUS → VBUS_IN; SH/SHIELD → GND_USB; A12/GND → GND_USB; B12/GND → GND_USB

**J2** — LiPo con NTC, S3B-PH-SM4-TB(LF)(SN), JST_PH_S3B-PH-SM4-TB_1x03-1MP_P2.00mm_Horizontal  
1/Pin_1 → VBAT; 2/Pin_2 → BQ_TS; 3/Pin_3 → GND

**J3** — microSD, DM3AT-SF-PEJM5, microSD_HC_Hirose_DM3AT-SF-PEJM5  
1/DAT2 → SD_D2; 2/DAT3/CD → SD_D3; 3/CMD → SD_CMD; 4/VDD → +3V3; 5/CLK → SD_CLK; 6/VSS → GND; 7/DAT0 → SD_D0; 8/DAT1 → SD_D1; 9/DET_B → GND; 10/DET_A → SD_DET; SH/SHIELD → GND

**J4** — Depuracion (interno), sin referencia, PinHeader_1x04_P2.54mm_Vertical **[SIN MONTAR]**  
1/Pin_1 → +3V3; 2/Pin_2 → TXD0; 3/Pin_3 → RXD0; 4/Pin_4 → GND

**J5** — Marcas ERP (interno, requiere aislador), sin referencia, PinHeader_1x03_P2.54mm_Vertical **[SIN MONTAR]**  
1/Pin_1 → +3V3; 2/Pin_2 → TRIG_IN; 3/Pin_3 → GND

**J11** — CH1, 8R003661902F, Touchproof_P1_36619  
1/E → E1N

**J12** — CH2, 8R003661902F, Touchproof_P1_36619  
1/E → E2N

**J13** — CH3, 8R003661902F, Touchproof_P1_36619  
1/E → E3N

**J14** — CH4, 8R003661902F, Touchproof_P1_36619  
1/E → E4N

**J15** — CH5, 8R003661902F, Touchproof_P1_36619  
1/E → E5N

**J16** — CH6, 8R003661902F, Touchproof_P1_36619  
1/E → E6N

**J17** — CH7, 8R003661902F, Touchproof_P1_36619  
1/E → E7N

**J18** — CH8, 8R003661902F, Touchproof_P1_36619  
1/E → E8N

**J19** — REF, 8R003661901F, Touchproof_P1_36619  
1/E → E_REF

**J20** — BIAS, 8R003661903F, Touchproof_P1_36619  
1/E → E_BIAS

**J21** — CH1+ (bipolar), 8R003661907F, Touchproof_P1_36619  
1/E → E1P

**J22** — CH2+ (bipolar), 8R003661907F, Touchproof_P1_36619  
1/E → E2P

**J23** — CH3+ (bipolar), 36619 (8R0036619xxF), Touchproof_P1_36619 **[SIN MONTAR]**  
1/E → E3P

**J24** — CH4+ (bipolar), 36619 (8R0036619xxF), Touchproof_P1_36619 **[SIN MONTAR]**  
1/E → E4P

**PS1** — THM 3-0511WI, THM 3-0511WI, Converter_DCDC_TRACO_THM3WI  
2/-VIN → GND_USB; 11/NC → (sin conectar); 14/+VOUT → V_ISO; 16/-VOUT → GND; 22/+VIN → VBUS_USB; 23/+VIN → VBUS_USB

**Q1** — AO3401A, AO3401A, SOT-23  
1/G → ~{PGOOD}; 2/S → +3V3; 3/D → USB_PIN

**SW1** — ENCENDIDO, PCM12SMTR, SW_SPDT_PCM12  
1/A → VSYS; 2/B → PWR_EN; 3/C → GND

**TP5** — CH5+, sin referencia, TestPoint_THTPad_D2.0mm_Drill1.0mm  
1 → E5P

**TP6** — CH6+, sin referencia, TestPoint_THTPad_D2.0mm_Drill1.0mm  
1 → E6P

**TP7** — CH7+, sin referencia, TestPoint_THTPad_D2.0mm_Drill1.0mm  
1 → E7P

**TP8** — CH8+, sin referencia, TestPoint_THTPad_D2.0mm_Drill1.0mm  
1 → E8P

**U1** — USBLC6-2SC6, USBLC6-2SC6, SOT-23-6  
1/I/O1 → USB_DP; 2/GND → GND_USB; 3/I/O2 → USB_DN; 4/I/O2 → USB_DN; 5/VBUS → VBUS_USB; 6/I/O1 → USB_DP

**U2** — ADuM4160BRIZ, ADUM4160BRIZ-RL, Texas_DW0016B_SOIC-16W_HV  
1/VBUS1 → VBUS_USB; 2/GND1 → GND_USB; 3/V3P3V1 → ISO_3V3_1; 4/PDEN → ISO_3V3_1; 5/SPU → ISO_3V3_1; 6/UD- → ISO_UDN; 7/UD+ → ISO_UDP; 8/GND1 → GND_USB; 9/GND2 → GND; 10/DD+ → ISO_DDP; 11/DD- → ISO_DDN; 12/PIN → USB_PIN; 13/SPD → ISO_3V3_2; 14/V3P3V2 → ISO_3V3_2; 15/GND2 → GND; 16/VBUS2 → V_ISO

**U3** — BQ24074RGT, BQ24074RGTR, VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm  
1/TS → BQ_TS; 2/BAT → VBAT; 3/BAT → VBAT; 4/~{CE} → GND; 5/EN2 → V_ISO; 6/EN1 → GND; 7/~{PGOOD} → ~{PGOOD}; 8/VSS → GND; 9/~{CHG} → ~{CHG}; 10/OUT → VSYS; 11/OUT → VSYS; 12/ILIM → BQ_ILIM; 13/IN → V_ISO; 14/TMR → BQ_TMR; 15/ITERM → BQ_ITERM; 16/ISET → BQ_ISET; 17/VSS → GND

**U4** — TPS63802DLA, TPS63802DLAR, Texas_DLA0010A_VSON-HR-10_2x3mm_P0.5mm  
1/EN → PWR_EN; 2/MODE → PWR_EN; 3/AGND → GND; 4/FB → FB_3V3; 5/PG → (sin conectar); 6/VOUT → +3V3; 7/L2 → BB_L2; 8/GND → GND; 9/L1 → BB_L1; 10/VIN → VSYS

**U5** — TPS61023DRL, TPS61023DRLR, SOT-563  
1/FB → FB_5V3; 2/EN → AN_EN; 3/VIN → VSYS; 4/GND → GND; 5/SW → BST_SW; 6/VOUT → V5P3

**U6** — TPS7A2050PDQN, TPS7A2050PDQNR, Texas_X2SON-4_1x1mm_P0.65mm  
1/OUT → +5VA; 2/GND → GNDA; 3/EN → V5P3_F; 4/IN → V5P3_F; 5/Pad → GNDA

**U7** — TPS7A2033PDBVR, TPS7A2033PDBVR, SOT-23-5  
1/IN → V5P3; 2/GND → GND; 3/EN → V5P3; 4/NC → (sin conectar); 5/OUT → ADS_DVDD

**U8** — ADS1299IPAG, ADS1299IPAGR, TQFP-64_10x10mm_P0.5mm  
1/IN8N → IN8N; 2/IN8P → IN8P; 3/IN7N → IN7N; 4/IN7P → IN7P; 5/IN6N → IN6N; 6/IN6P → IN6P; 7/IN5N → IN5N; 8/IN5P → IN5P; 9/IN4N → IN4N; 10/IN4P → IN4P; 11/IN3N → IN3N; 12/IN3P → IN3P; 13/IN2N → IN2N; 14/IN2P → IN2P; 15/IN1N → IN1N; 16/IN1P → IN1P; 17/SRB1 → (sin conectar); 18/SRB2 → SRB2; 19/AVDD → +5VA; 20/AVSS → GNDA; 21/AVDD → +5VA; 22/AVDD → +5VA; 23/AVSS → GNDA; 24/VREFP → VREFP; 25/VREFN → GNDA; 26/VCAP4 → VCAP4; 27/NC → (sin conectar); 28/VCAP1 → VCAP1; 29/NC → (sin conectar); 30/VCAP2 → VCAP2; 31/RESV1 → GND; 32/AVSS → GNDA; 33/DGND → GND; 34/DIN → ADS_MOSI; 35/~{PWDN} → ~{ADS_PWDN}; 36/~{RESET} → ~{ADS_RST}; 37/CLK → ADS_CLK; 38/START → ADS_START; 39/~{CS} → ~{ADS_CS}; 40/SCLK → ADS_SCLK; 41/DAISY_IN → GND; 42/GPIO1 → GPIO1; 43/DOUT → ADS_MISO; 44/GPIO2 → GPIO2; 45/GPIO3 → GPIO3; 46/GPIO4 → GPIO4; 47/~{DRDY} → ~{ADS_DRDY}; 48/DVDD → ADS_DVDD; 49/DGND → GND; 50/DVDD → ADS_DVDD; 51/DGND → GND; 52/CLKSEL → ADS_DVDD; 53/AVSS1 → GNDA; 54/AVDD1 → +5VA; 55/VCAP3 → VCAP3; 56/AVDD → +5VA; 57/AVSS → GNDA; 58/AVSS → GNDA; 59/AVDD → +5VA; 60/BIASREF → (sin conectar); 61/BIASINV → BIASINV; 62/BIASIN → BIASOUT; 63/BIASOUT → BIASOUT; 64/RESERVED → (sin conectar)

**U9** — ESP32-S3-WROOM-1-N16R8, ESP32-S3-WROOM-1-N16R8, ESP32-S3-WROOM-1  
1/GND → GND; 2/3V3 → +3V3; 3/EN → ESP_EN; 4/IO4 → TRIG_IN; 5/IO5 → (sin conectar); 6/IO6 → (sin conectar); 7/IO7 → (sin conectar); 8/IO15 → ~{PGOOD}; 9/IO16 → ~{CHG}; 10/IO17 → AN_EN; 11/IO18 → ~{ESP_PWDN}; 12/IO8 → ~{ESP_RST}; 13/USB_D- → ESP_DN; 14/USB_D+ → ESP_DP; 15/IO3 → (sin conectar); 16/IO46 → (sin conectar); 17/IO9 → ESP_START; 18/IO10 → ESP_CS; 19/IO11 → ESP_MOSI; 20/IO12 → ESP_SCLK; 21/IO13 → ADS_MISO; 22/IO14 → ~{ADS_DRDY}; 23/IO21 → LED_ST; 24/IO47 → SD_D3; 25/IO48 → SD_DET; 26/IO45 → (sin conectar); 27/IO0 → ESP_BOOT; 28/IO35 → (sin conectar); 29/IO36 → (sin conectar); 30/IO37 → (sin conectar); 31/IO38 → SD_CMD; 32/IO39 → SD_CLK_R; 33/IO40 → SD_D0; 34/IO41 → SD_D1; 35/IO42 → SD_D2; 36/RXD0 → RXD0; 37/TXD0 → TXD0; 38/IO2 → (sin conectar); 39/IO1 → VBAT_SNS; 40/GND → GND; 41/GND → GND

**U10** — SN74LVC244A, SN74LVC244APWR, TSSOP-20_4.4x6.5mm_P0.65mm  
1/1OE → GND; 2/1A0 → ESP_SCLK; 3/2Y0 → ~{ADS_RST}; 4/1A1 → ESP_MOSI; 5/2Y1 → ~{ADS_PWDN}; 6/1A2 → ESP_CS; 7/2Y2 → (sin conectar); 8/1A3 → ESP_START; 9/2Y3 → (sin conectar); 10/GND → GND; 11/2A3 → GND; 12/1Y3 → ADS_START; 13/2A2 → GND; 14/1Y2 → BUF_CS; 15/2A1 → ~{ESP_PWDN}; 16/1Y1 → BUF_MOSI; 17/2A0 → ~{ESP_RST}; 18/1Y0 → BUF_SCLK; 19/2OE → GND; 20/VCC → ADS_DVDD


### 6.2 Piezas de dos terminales

| Ref. | Valor | Terminal 1 | Terminal 2 | Referencia |
|---|---|---|---|---|
| C1 | 4.7u 25V | VBUS_USB | GND_USB | CL21A475KAQNNNE |
| C2 | 1u | VBUS_USB | GND_USB | CL10A105KB8NNNC |
| C3 | 100n | VBUS_USB | GND_USB | CC0603KRX7R9BB104 |
| C4 | 1u | ISO_3V3_1 | GND_USB | CL10A105KB8NNNC |
| C5 | 100n | ISO_3V3_1 | GND_USB | CC0603KRX7R9BB104 |
| C6 | 10u 25V | V_ISO | GND | CL21A106KAYNNNE |
| C7 | 1u | V_ISO | GND | CL10A105KB8NNNC |
| C8 | 100n | V_ISO | GND | CC0603KRX7R9BB104 |
| C9 | 1u | ISO_3V3_2 | GND | CL10A105KB8NNNC |
| C10 | 100n | ISO_3V3_2 | GND | CC0603KRX7R9BB104 |
| C11 | 10u | VSYS | GND | CL21A106KAYNNNE |
| C12 | 10u | VBAT | GND | CL21A106KAYNNNE |
| C13 | 100n | VBAT_SNS | GND | CC0603KRX7R9BB104 |
| C14 | 10u | VSYS | GND | CL21A106KAYNNNE |
| C15 | 22u | +3V3 | GND | CL21A226MAQNNNE |
| C16 | 22u | +3V3 | GND | CL21A226MAQNNNE |
| C17 | 10u | VSYS | GND | CL21A106KAYNNNE |
| C18 | 22u | V5P3 | GND | CL21A226MAQNNNE |
| C19 | 10u | V5P3_F | GNDA | CL21A106KAYNNNE |
| C20 | 10u | +5VA | GNDA | CL21A106KAYNNNE |
| C21 | 1u | V5P3 | GND | CL10A105KB8NNNC |
| C22 | 10u | ADS_DVDD | GND | CL21A106KAYNNNE |
| C31 | 47p C0G 5% | IN1N | IN1P | CL10C470JB8NNNC |
| C32 | 47p C0G 5% | IN2N | IN2P | CL10C470JB8NNNC |
| C33 | 47p C0G 5% | IN3N | IN3P | CL10C470JB8NNNC |
| C34 | 47p C0G 5% | IN4N | IN4P | CL10C470JB8NNNC |
| C35 | 47p C0G 5% | IN5N | IN5P | CL10C470JB8NNNC |
| C36 | 47p C0G 5% | IN6N | IN6P | CL10C470JB8NNNC |
| C37 | 47p C0G 5% | IN7N | IN7P | CL10C470JB8NNNC |
| C38 | 47p C0G 5% | IN8N | IN8P | CL10C470JB8NNNC |
| C41 | por ajustar **[SIN MONTAR]** | IN1N | GNDA |  |
| C42 | por ajustar **[SIN MONTAR]** | IN2N | GNDA |  |
| C43 | por ajustar **[SIN MONTAR]** | IN3N | GNDA |  |
| C44 | por ajustar **[SIN MONTAR]** | IN4N | GNDA |  |
| C45 | por ajustar **[SIN MONTAR]** | IN5N | GNDA |  |
| C46 | por ajustar **[SIN MONTAR]** | IN6N | GNDA |  |
| C47 | por ajustar **[SIN MONTAR]** | IN7N | GNDA |  |
| C48 | por ajustar **[SIN MONTAR]** | IN8N | GNDA |  |
| C49 | por ajustar **[SIN MONTAR]** | SRB2 | GNDA |  |
| C50 | 47n C0G | BIASOUT | BIASINV | GRM31M5C1H473JA01L |
| C51 | 100u 6.3V | VCAP1 | GNDA | GRM32ER60J107ME20L |
| C52 | 1u | VCAP2 | GNDA | CL10A105KB8NNNC |
| C53 | 1u | VCAP3 | GNDA | CL10A105KB8NNNC |
| C54 | 100n | VCAP3 | GNDA | CC0603KRX7R9BB104 |
| C55 | 1u | VCAP4 | GNDA | CL10A105KB8NNNC |
| C56 | 10u | VREFP | GNDA | CL21A106KAYNNNE |
| C57 | 100n | VREFP | GNDA | CC0603KRX7R9BB104 |
| C58 | 1u | +5VA | GNDA | CL10A105KB8NNNC |
| C59 | 100n | +5VA | GNDA | CC0603KRX7R9BB104 |
| C60 | 1u | +5VA | GNDA | CL10A105KB8NNNC |
| C61 | 100n | +5VA | GNDA | CC0603KRX7R9BB104 |
| C62 | 1u | +5VA | GNDA | CL10A105KB8NNNC |
| C63 | 100n | +5VA | GNDA | CC0603KRX7R9BB104 |
| C64 | 1u | ADS_DVDD | GND | CL10A105KB8NNNC |
| C65 | 100n | ADS_DVDD | GND | CC0603KRX7R9BB104 |
| C66 | 1u | ESP_EN | GND | CL10A105KB8NNNC |
| C67 | 22u | +3V3 | GND | CL21A226MAQNNNE |
| C68 | 100n | +3V3 | GND | CC0603KRX7R9BB104 |
| C69 | 10u | +3V3 | GND | CL21A106KAYNNNE |
| C70 | 100n | +3V3 | GND | CC0603KRX7R9BB104 |
| C71 | 100n | ADS_DVDD | GND | CC0603KRX7R9BB104 |
| D5 | verde | GND | LED_A | KT-0603YG |
| F1 | 1A PTC | VBUS_IN | VBUS_USB | nSMD100-16V |
| FB1 | 600R@100MHz | V5P3 | V5P3_F | BLM18KG601SN1D |
| L1 | 470n 7.5A | BB_L1 | BB_L2 | FXL0420-R47-M |
| L2 | 1u 6A | VSYS | BST_SW | FXL0420-1R0-M |
| NT1 | AGND-DGND | GNDA | GND |  |
| R1 | 5.1k | CC1 | GND_USB | 0603WAF5101T5E |
| R2 | 5.1k | CC2 | GND_USB | 0603WAF5101T5E |
| R3 | 4.7k 1% | BQ_ILIM | GND | 0603WAF4701T5E |
| R4 | 2.2k 1% | BQ_ISET | GND | 0603WAF2201T5E |
| R5 | 3k 1% | BQ_ITERM | GND | 0603WAF3001T5E |
| R6 | 68k 1% | BQ_TMR | GND | 0603WAF6802T5E |
| R7 | 10k **[SIN MONTAR]** | BQ_TS | GND |  |
| R8 | 100k | ~{PGOOD} | +3V3 | 0603WAF1003T5E |
| R9 | 100k | ~{CHG} | +3V3 | 0603WAF1003T5E |
| R10 | 1M 1% | VBAT | VBAT_SNS | 0603WAF1004T5E |
| R11 | 1M 1% | VBAT_SNS | GND | 0603WAF1004T5E |
| R12 | 511k 1% | +3V3 | FB_3V3 | 0603WAF5113T5E |
| R13 | 91k 1% | FB_3V3 | GND | 0603WAF9102T5E |
| R14 | 1M | PWR_EN | GND | 0603WAF1004T5E |
| R15 | 47k 0.1% | V5P3 | FB_5V3 | RT0603BRD0747KL |
| R16 | 5.9k 0.1% | FB_5V3 | GND | RT0603BRD075K9L |
| R17 | 100k | AN_EN | GND | 0603WAF1003T5E |
| R21 | 62k 0.1% | E1N | IN1N | RT0603BRD0762KL |
| R22 | 62k 0.1% | E2N | IN2N | RT0603BRD0762KL |
| R23 | 62k 0.1% | E3N | IN3N | RT0603BRD0762KL |
| R24 | 62k 0.1% | E4N | IN4N | RT0603BRD0762KL |
| R25 | 62k 0.1% | E5N | IN5N | RT0603BRD0762KL |
| R26 | 62k 0.1% | E6N | IN6N | RT0603BRD0762KL |
| R27 | 62k 0.1% | E7N | IN7N | RT0603BRD0762KL |
| R28 | 62k 0.1% | E8N | IN8N | RT0603BRD0762KL |
| R31 | 62k 0.1% | E1P | IN1P | RT0603BRD0762KL |
| R32 | 62k 0.1% | E2P | IN2P | RT0603BRD0762KL |
| R33 | 62k 0.1% **[SIN MONTAR]** | E3P | IN3P |  |
| R34 | 62k 0.1% **[SIN MONTAR]** | E4P | IN4P |  |
| R35 | 62k 0.1% **[SIN MONTAR]** | E5P | IN5P |  |
| R36 | 62k 0.1% **[SIN MONTAR]** | E6P | IN6P |  |
| R37 | 62k 0.1% **[SIN MONTAR]** | E7P | IN7P |  |
| R38 | 62k 0.1% **[SIN MONTAR]** | E8P | IN8P |  |
| R39 | 62k 0.1% | E_REF | SRB2 | RT0603BRD0762KL |
| R40 | 120k 1% | BIASOUT | E_BIAS | 0603WAF1203T5E |
| R41 | 1M | BIASOUT | BIASINV | 0603WAF1004T5E |
| R42 | 10k | GPIO1 | GND | 0603WAF1002T5E |
| R43 | 10k | GPIO2 | GND | 0603WAF1002T5E |
| R44 | 10k | GPIO3 | GND | 0603WAF1002T5E |
| R45 | 10k | GPIO4 | GND | 0603WAF1002T5E |
| R46 | 10k | ADS_CLK | GND | 0603WAF1002T5E |
| R47 | 10k | ESP_START | GND | 0603WAF1002T5E |
| R48 | 10k | ~{ESP_RST} | GND | 0603WAF1002T5E |
| R49 | 10k | ~{ESP_PWDN} | GND | 0603WAF1002T5E |
| R50 | 10k | ESP_CS | +3V3 | 0603WAF1002T5E |
| R51 | 10k | +3V3 | ESP_EN | 0603WAF1002T5E |
| R52 | 10k | +3V3 | ESP_BOOT | 0603WAF1002T5E |
| R53 | 100k | TRIG_IN | GND | 0603WAF1003T5E |
| R54 | 1k | LED_ST | LED_A | 0603WAF1001T5E |
| R55 | 33 | BUF_SCLK | ADS_SCLK | 0603WAF330JT5E |
| R56 | 33 | BUF_MOSI | ADS_MOSI | 0603WAF330JT5E |
| R57 | 33 | BUF_CS | ~{ADS_CS} | 0603WAF330JT5E |
| R58 | 10k | +3V3 | SD_CMD | 0603WAF1002T5E |
| R59 | 10k | +3V3 | SD_D0 | 0603WAF1002T5E |
| R60 | 10k | +3V3 | SD_D1 | 0603WAF1002T5E |
| R61 | 10k | +3V3 | SD_D2 | 0603WAF1002T5E |
| R62 | 10k | +3V3 | SD_D3 | 0603WAF1002T5E |
| R63 | 10k | +3V3 | SD_DET | 0603WAF1002T5E |
| R64 | 33 | SD_CLK_R | SD_CLK | 0603WAF330JT5E |
| R65 | 24 1% | USB_DN | ISO_UDN | 0603WAF240JT5E |
| R66 | 24 1% | USB_DP | ISO_UDP | 0603WAF240JT5E |
| R67 | 24 1% | ISO_DDN | ESP_DN | 0603WAF240JT5E |
| R68 | 24 1% | ISO_DDP | ESP_DP | 0603WAF240JT5E |
| R69 | 10k | ESP_SCLK | GND | 0603WAF1002T5E |
| R70 | 10k | ESP_MOSI | GND | 0603WAF1002T5E |
| R71 | 100k | USB_PIN | GND | 0603WAF1003T5E |
| SW2 | RESET | ESP_EN | GND | TS-1187A-B-A-B |
| SW3 | BOOT | ESP_BOOT | GND | TS-1187A-B-A-B |

### 6.3 Redes

- **+3V3**: C15.1, C16.1, C67.1, C68.1, C69.1, C70.1, J3.4, J4.1, J5.1, Q1.2, R12.1, R50.2, R51.1, R52.1, R58.1, R59.1, R60.1, R61.1, R62.1, R63.1, R8.2, R9.2, U4.6, U9.2
- **+5VA**: C20.1, C58.1, C59.1, C60.1, C61.1, C62.1, C63.1, U6.1, U8.19, U8.21, U8.22, U8.54, U8.56, U8.59
- **ADS_CLK**: R46.1, U8.37
- **ADS_DVDD**: C22.1, C64.1, C65.1, C71.1, U10.20, U7.5, U8.48, U8.50, U8.52
- **ADS_MISO**: U8.43, U9.21
- **ADS_MOSI**: R56.2, U8.34
- **ADS_SCLK**: R55.2, U8.40
- **ADS_START**: U10.12, U8.38
- **AN_EN**: R17.1, U5.2, U9.10
- **BB_L1**: L1.1, U4.9
- **BB_L2**: L1.2, U4.7
- **BIASINV**: C50.2, R41.2, U8.61
- **BIASOUT**: C50.1, R40.1, R41.1, U8.62, U8.63
- **BQ_ILIM**: R3.1, U3.12
- **BQ_ISET**: R4.1, U3.16
- **BQ_ITERM**: R5.1, U3.15
- **BQ_TMR**: R6.1, U3.14
- **BQ_TS**: J2.2, R7.1, U3.1
- **BST_SW**: L2.2, U5.5
- **BUF_CS**: R57.1, U10.14
- **BUF_MOSI**: R56.1, U10.16
- **BUF_SCLK**: R55.1, U10.18
- **CC1**: J1.A5, R1.1
- **CC2**: J1.B5, R2.1
- **E1N**: D3.5, J11.1, R21.1
- **E1P**: D4.1, J21.1, R31.1
- **E2N**: D3.2, J12.1, R22.1
- **E2P**: D3.4, J22.1, R32.1
- **E3N**: D2.5, J13.1, R23.1
- **E3P**: D3.1, J23.1, R33.1
- **E4N**: D2.2, J14.1, R24.1
- **E4P**: D2.4, J24.1, R34.1
- **E5N**: D2.1, J15.1, R25.1
- **E5P**: R35.1, TP5.1
- **E6N**: D1.5, J16.1, R26.1
- **E6P**: R36.1, TP6.1
- **E7N**: D1.4, J17.1, R27.1
- **E7P**: R37.1, TP7.1
- **E8N**: D1.2, J18.1, R28.1
- **E8P**: R38.1, TP8.1
- **ESP_BOOT**: R52.2, SW3.1, U9.27
- **ESP_CS**: R50.1, U10.6, U9.18
- **ESP_DN**: R67.2, U9.13
- **ESP_DP**: R68.2, U9.14
- **ESP_EN**: C66.1, R51.2, SW2.1, U9.3
- **ESP_MOSI**: R70.1, U10.4, U9.19
- **ESP_SCLK**: R69.1, U10.2, U9.20
- **ESP_START**: R47.1, U10.8, U9.17
- **E_BIAS**: D1.1, J20.1, R40.2
- **E_REF**: D4.2, J19.1, R39.1
- **FB_3V3**: R12.2, R13.1, U4.4
- **FB_5V3**: R15.2, R16.1, U5.1
- **GND**: C10.2, C11.2, C12.2, C13.2, C14.2, C15.2, C16.2, C17.2, C18.2, C21.2, C22.2, C6.2, C64.2, C65.2, C66.2, C67.2, C68.2, C69.2, C7.2, C70.2, C71.2, C8.2, C9.2, D5.1, J2.3, J3.6, J3.9, J3.SH, J4.4, J5.3, NT1.2, PS1.16, R11.2, R13.2, R14.2, R16.2, R17.2, R3.2, R4.2, R42.2, R43.2, R44.2, R45.2, R46.2, R47.2, R48.2, R49.2, R5.2, R53.2, R6.2, R69.2, R7.2, R70.2, R71.2, SW1.3, SW2.2, SW3.2, U10.1, U10.10, U10.11, U10.13, U10.19, U2.15, U2.9, U3.17, U3.4, U3.6, U3.8, U4.3, U4.8, U5.4, U7.2, U8.31, U8.33, U8.41, U8.49, U8.51, U9.1, U9.40, U9.41
- **GNDA**: C19.2, C20.2, C41.2, C42.2, C43.2, C44.2, C45.2, C46.2, C47.2, C48.2, C49.2, C51.2, C52.2, C53.2, C54.2, C55.2, C56.2, C57.2, C58.2, C59.2, C60.2, C61.2, C62.2, C63.2, D1.3, D1.8, D2.3, D2.8, D3.3, D3.8, D4.3, D4.8, NT1.1, U6.2, U6.5, U8.20, U8.23, U8.25, U8.32, U8.53, U8.57, U8.58
- **GND_USB**: C1.2, C2.2, C3.2, C4.2, C5.2, J1.A1, J1.A12, J1.B1, J1.B12, J1.SH, PS1.2, R1.2, R2.2, U1.2, U2.2, U2.8
- **GPIO1**: R42.1, U8.42
- **GPIO2**: R43.1, U8.44
- **GPIO3**: R44.1, U8.45
- **GPIO4**: R45.1, U8.46
- **IN1N**: C31.1, C41.1, R21.2, U8.15
- **IN1P**: C31.2, R31.2, U8.16
- **IN2N**: C32.1, C42.1, R22.2, U8.13
- **IN2P**: C32.2, R32.2, U8.14
- **IN3N**: C33.1, C43.1, R23.2, U8.11
- **IN3P**: C33.2, R33.2, U8.12
- **IN4N**: C34.1, C44.1, R24.2, U8.9
- **IN4P**: C34.2, R34.2, U8.10
- **IN5N**: C35.1, C45.1, R25.2, U8.7
- **IN5P**: C35.2, R35.2, U8.8
- **IN6N**: C36.1, C46.1, R26.2, U8.5
- **IN6P**: C36.2, R36.2, U8.6
- **IN7N**: C37.1, C47.1, R27.2, U8.3
- **IN7P**: C37.2, R37.2, U8.4
- **IN8N**: C38.1, C48.1, R28.2, U8.1
- **IN8P**: C38.2, R38.2, U8.2
- **ISO_3V3_1**: C4.1, C5.1, U2.3, U2.4, U2.5
- **ISO_3V3_2**: C10.1, C9.1, U2.13, U2.14
- **ISO_DDN**: R67.1, U2.11
- **ISO_DDP**: R68.1, U2.10
- **ISO_UDN**: R65.2, U2.6
- **ISO_UDP**: R66.2, U2.7
- **LED_A**: D5.2, R54.2
- **LED_ST**: R54.1, U9.23
- **PWR_EN**: R14.1, SW1.2, U4.1, U4.2
- **RXD0**: J4.3, U9.36
- **SD_CLK**: J3.5, R64.2
- **SD_CLK_R**: R64.1, U9.32
- **SD_CMD**: J3.3, R58.2, U9.31
- **SD_D0**: J3.7, R59.2, U9.33
- **SD_D1**: J3.8, R60.2, U9.34
- **SD_D2**: J3.1, R61.2, U9.35
- **SD_D3**: J3.2, R62.2, U9.24
- **SD_DET**: J3.10, R63.2, U9.25
- **SRB2**: C49.1, R39.2, U8.18
- **TRIG_IN**: J5.2, R53.1, U9.4
- **TXD0**: J4.2, U9.37
- **USB_DN**: J1.A7, J1.B7, R65.1, U1.3, U1.4
- **USB_DP**: J1.A6, J1.B6, R66.1, U1.1, U1.6
- **USB_PIN**: Q1.3, R71.1, U2.12
- **V5P3**: C18.1, C21.1, FB1.1, R15.1, U5.6, U7.1, U7.3
- **V5P3_F**: C19.1, FB1.2, U6.3, U6.4
- **VBAT**: C12.1, J2.1, R10.1, U3.2, U3.3
- **VBAT_SNS**: C13.1, R10.2, R11.1, U9.39
- **VBUS_IN**: F1.1, J1.A4, J1.A9, J1.B4, J1.B9
- **VBUS_USB**: C1.1, C2.1, C3.1, F1.2, PS1.22, PS1.23, U1.5, U2.1
- **VCAP1**: C51.1, U8.28
- **VCAP2**: C52.1, U8.30
- **VCAP3**: C53.1, C54.1, U8.55
- **VCAP4**: C55.1, U8.26
- **VREFP**: C56.1, C57.1, U8.24
- **VSYS**: C11.1, C14.1, C17.1, L2.1, SW1.1, U3.10, U3.11, U4.10, U5.3
- **V_ISO**: C6.1, C7.1, C8.1, PS1.14, U2.16, U3.13, U3.5
- **~{ADS_CS}**: R57.2, U8.39
- **~{ADS_DRDY}**: U8.47, U9.22
- **~{ADS_PWDN}**: U10.5, U8.35
- **~{ADS_RST}**: U10.3, U8.36
- **~{CHG}**: R9.1, U3.9, U9.9
- **~{ESP_PWDN}**: R49.1, U10.15, U9.11
- **~{ESP_RST}**: R48.1, U10.17, U9.12
- **~{PGOOD}**: Q1.1, R8.1, U3.7, U9.8

## 7. Comprobaciones hechas

- ERC de KiCad: 0 avisos.
- DRC de KiCad: 4 DRC violations; 0 unconnected pads; 0 Footprint errors. Las infracciones son avisos de serigrafía.
- Ninguna señal corre fuera de su masa (`revisar_masas.py`); solo cruza V5P3_F, la alimentación del regulador analógico.
- Patillas y medidas de U9, J1 y J3, y patillas de Q1, comparadas con el plano del fabricante.
- La regla de 8 mm salta si se mete una pista en la barrera.
- El trazado es automático (Freerouting), salvo el nodo de conmutación de U5 y las vías de masa críticas.
- BIAS: solo un modelo lineal propio.
- Convertidores U4 y U5: simulados con los modelos de TI (sección 5), sin medidas reales.
- **Sin hacer:** medidas, revisión por un especialista y prueba de las huellas con piezas reales.

## 8. Presupuesto

### Presupuesto estimado: 5 placas montadas

**Es una estimación, no una oferta.** Precios en dólares, sin IVA, consultados el 29-12-2026. Las piezas y las tarifas de montaje salen de páginas públicas; la placa desnuda, los envíos y los márgenes son suposiciones mías.

| Concepto | 5 placas | Por placa |
|---|---:|---:|
| Componentes | 997,08 | 199,42 |
| Montaje ([tarifas de JLCPCB](https://jlcpcb.com/help/article/pcb-assembly-price)) | 170,11 | 34,02 |
| Placa desnuda de 4 capas (**supuesto**) | 40 a 120 | 8 a 24 |
| Envíos y portes de proveedores (**supuesto**) | 60 a 140 | 12 a 28 |
| Mermas y mínimos de compra (**supuesto**) | 0 a 10 % | |
| **Total sin IVA** | **1267 a 1527** | **253 a 305** |
| Total con 21 % de IVA | 1533 a 1848 | 307 a 370 |

No incluye batería, caja, electrodos, cables ni aranceles.

#### Dónde se va el dinero

| Pieza | Cant. | USD/ud. | USD/placa | Proveedor | Existencias |
|---|---:|---:|---:|---|---:|
| ADS1299IPAGR | 1 | 59,55 | 59,55 | LCSC | 638 |
| THM 3-0511WI | 1 | 46,75 | 46,75 | DigiKey | 54 |
| 8R003661902F | 8 | 5,28 | 42,24 | DigiKey | 2052 |
| ADUM4160BRIZ-RL | 1 | 12,47 | 12,47 | LCSC | 100 |
| 8R003661907F | 2 | 5,28 | 10,56 | DigiKey | sin confirmar |
| ESP32-S3-WROOM-1-N16R8 | 1 | 5,36 | 5,36 | LCSC | 27799 |
| 8R003661903F | 1 | 5,28 | 5,28 | DigiKey | sin confirmar |
| 8R003661901F | 1 | 5,18 | 5,18 | DigiKey | 622 |
| BQ24074RGTR | 1 | 2,05 | 2,05 | LCSC | 3878 |
| PCM12SMTR | 1 | 1,27 | 1,27 | LCSC | 4541 |
| USB4105-GF-A | 1 | 1,02 | 1,02 | LCSC | 749 |
| CL21A226MAQNNNE | 4 | 0,24 | 0,95 | LCSC | 3634641 |
| TPS63802DLAR | 1 | 0,92 | 0,92 | LCSC | 19615 |
| DM3AT-SF-PEJM5 | 1 | 0,89 | 0,89 | LCSC | 2461 |
| CL21A106KAYNNNE | 10 | 0,07 | 0,69 | LCSC | 9450301 |
| RT0603BRD0762KL | 11 | 0,05 | 0,53 | LCSC | 34629 |
| Otras 36 referencias | | | 3,70 | LCSC | |

#### Montaje, partida a partida

| Concepto | USD |
|---|---:|
| Preparación (una cara) | 25,56 |
| Plantilla | 8,21 |
| Carga de 47 tipos de pieza × 1,53 | 71,91 |
| Soldadura SMD (unas 700 uniones × 5 × 0,0016) | 5,60 |
| Soldadura manual: mano de obra | 3,58 |
| Soldadura manual: 42 uniones × 5 × 0,0164 | 3,44 |
| Gestión | 14,93 |
| Utillaje | 16,42 |
| Rayos X × 5 | 8,20 |
| Almacenaje de plantilla y utillaje | 9,86 |
| Recargo por placa suelta × 5 | 2,40 |

#### Qué confirmar al pedir la oferta

- Los precios de LCSC son los que muestra su catálogo; por pocas unidades pueden subir.
- El convertidor Traco y los 12 conectores no están en LCSC: el montador tendría que comprarlos fuera o recibirlos de nosotros.
- Las existencias de los conectores rojo y negro vienen de un listado de DigiKey que puede estar desfasado; las de azul y verde no están confirmadas.
- El lector microSD aparece en LCSC con el sufijo «(21)». Confirmar que es la misma pieza que el DM3AT-SF-PEJM5.
- Del aislador ADuM4160BRIZ había 100 unidades. La alternativa con la misma huella es el ISOUSB111DWR (con R65 a R68 de 0 Ω).
- Revisar la rotación de cada pieza en el visor del montador: la referencia de ángulo de KiCad y la suya no siempre coinciden.
