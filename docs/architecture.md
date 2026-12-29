# Arquitectura de Hardware — PinaEEG

> **Estado:** Documento de especificación inicial (borrador de diseño). Los valores de componentes, pines y márgenes eléctricos marcados como **PENDIENTE DE DATASHEET** deben confirmarse en el esquema KiCad antes de generar BOM definitiva o Gerbers.

## 1. Propósito y fronteras del sistema

**PinaEEG** es un sistema EEG de 8 canales basado en **ADS1299** y **ESP32** con aislamiento galvánico en el enlace USB (**ISO7721** + **CP2102N**). Su objetivo es mantener la seguridad eléctrica del usuario y minimizar el acoplamiento de ruido digital/RF sobre las entradas de microvoltios.

Fronteras explícitas:
- **Dentro del alcance:** dominio de paciente (analógico + digital aislado), enlace de programación/telemetría por USB aislado, transporte inalámbrico (WiFi/BT según firmware) y gestión de batería LiPo.
- **Fuera del alcance:** expansiones multicanal de terceros (p. ej. integraciones con FreeEEG32 alpha2) y sensores auxiliares descartados en la base del repo.

---

## 2. Dominios de tierra y segregación (AGND / DGND / USB_GND)

Para evitar que corrientes de conmutación (RF del ESP32, carga LiPo o bucles del PC) modulen la referencia de los electrodos, el diseño separa tres dominios:

| Dominio | Alcance típico | Regla de trazado y plano |
| :--- | :--- | :--- |
| **USB_GND** | Conector USB-C, ESD/TVS de bus, lado host del **CP2102N** y lado A (`VCC1`/`GND1`) del **ISO7721**. | Aislado galvánicamente del resto de la placa. Sin puentes de cobre ni planos compartidos con `DGND` o `AGND`. |
| **DGND** | **ESP32**, lado B (`VCC2`/`GND2`) del **ISO7721**, lógica digital y retornos de radio/SPI. | Plano de referencia continuo en la zona digital; mantener *keep-out* sin cobre bajo la antena del ESP32. |
| **AGND** | **ADS1299** (referencia analógica), redes RC de entrada de electrodos, desacoplo analógico y retorno del LDO analógico. | Plano continuo bajo las pistas de entrada de señal; no cruzar líneas SPI/reloj digitales sobre `AGND` de canales. |

### Unión controlada (Star Ground / Net Tie)
- **AGND** y **DGND** se unen en **un único punto** mediante un componente *Net Tie* (o puente definido en huella/reglas) cerca del nodo de alimentación/batería, evitando caminos cerrados que atraviesen la zona del ADC.
- Si se emplea fuente *boost* o regulador conmutado para generar rieles analógicos, verificar que el retorno de alta frecuencia no inyecte rizado en el plano `AGND` (priorizar filtrado LC y post-regulación LDO).

---

## 3. Aislamiento galvánico USB (ISO7721)

- **Topología:** `USB-C` -> protección/filtro de bus -> `CP2102N` (lado host) -> `ISO7721` -> `ESP32` (lado aislado).
- **Alimentación por lados:** el aislador debe recibir alimentación independiente en cada barrera (`USB_GND` en el lado del host/UART y `DGND` en el lado del ESP32).
- **Riesgo principal:** un error de referencia (cruzar `GND1` con `DGND` o compartir un cargador/cable con retorno común) anula el aislamiento y puede introducir ruido de red (50/60 Hz) o comprometer la seguridad.
- **Señales a aislar:** TX/RX UART (y, si aplica, líneas de control de flasheo/reset según el circuito de auto-programación elegido).

---

## 4. Alimentación por batería LiPo

- **Entrada:** celda LiPo nominal ~3,7 V (rango real ~3,0 V descargada a ~4,2 V cargada; confirmar en la celda específica).
- **Carga y protección:** etapa de carga USB y protección contra subtensión/sobrecarga/cortocircuito; revisar si la carga se bloquea o se aísla durante adquisiciones sensibles.
- **Rieles previstos:**
  - **Digital (3,3 V):** LDO o regulador dimensionado para picos de TX WiFi/BT del ESP32 y `VCC2` del `ISO7721`.
  - **Analógico (ADS1299):** rieles `AVDD`/`AVSS` y `DVDD` según configuración unipolar o bipolar elegida en el esquema, con margen de *dropout* garantizado a 3,0–3,3 V de batería.

---

## 5. Puntos abiertos a verificar en datasheet (bloqueantes antes de PCBA)

1. **ISO7721:** tiempos de propagación, corriente máxima por canal, requisitos de desacoplo en `VCC1`/`VCC2` y comportamiento ante pérdida de alimentación en uno de los lados.
2. **ADS1299:** combinaciones válidas de `AVDD`/`AVSS`/`DVDD`, secuencia de encendido/reset, `CLKSEL`, impedancia de entrada con filtros RC de electrodos y límites de modo común/BIAS.
3. **ESP32 (módulo concreto):** consumo pico en TX WiFi + BLE, pines *strapping* (`GPIO0`/boot, `EN`), *keep-out* mecánico de antena y compatibilidad de UART/SPI con el firmware.
4. **CP2102N y USB-C:** configuración de pines de control (RTS/DTR si se usa auto-reset), resistencias CC para USB-C y supresión ESD.
5. **Reguladores y carga LiPo:** *dropout* real a carga máxima, corriente de reposo (*quiescent current*), rizado de salida y compatibilidad con *Net Tie* / *Global Sourcing* en LCSC/JLCPCB.
