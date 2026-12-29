# Arquitectura de PinaEEG

**Propuesta, pendiente de aprobación.** Ningún componente está elegido en firme salvo indicación, y nada está probado.

## 1. Bloques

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
                         ║              ADS1299 ── protección y RC ── 14 touchproof
```

## 2. Una sola barrera de aislamiento

Un USB-C no permite saber si al otro lado hay una powerbank, un PC o un cargador de pared. Una powerbank tampoco es segura si a su vez está enchufada. Por eso se propone aislar **datos y alimentación** dentro del equipo.

| Opción | A favor | En contra |
|---|---|---|
| **A. Datos y alimentación aislados (propuesta)** | Un solo USB-C para cargar, usar powerbank, programar y capturar; no depende de accesorios | Más coste; el DC/DC mete ruido que hay que filtrar |
| B. USB sin aislar, captura bloqueada al conectarlo | Más barato | Sin powerbank ni captura por USB; el bloqueo no protege si los electrodos siguen puestos |
| C. Aislador externo | Placa más sencilla | La seguridad depende de que el usuario lo ponga |

Condiciones de la opción A:

- Ningún cobre, blindaje, tornillo ni conector cruza la barrera.
- Aislador USB válido para *full speed* (12 Mbit/s), la velocidad del ESP32-S3.
- Aislador y DC/DC con aislamiento reforzado apto para uso médico (2 MOPP), para no rehacer la placa si se busca certificación.
- La microSD y la batería quedan en el lado paciente y no son accesibles durante el uso.

## 3. Alimentación

- Analógico: el ADS1299 necesita de 4,75 a 5,25 V. El elevador debe dar más de 5 V para que el LDO posterior pueda regular.
- Digital: 3,3 V en todo el rango de la LiPo, con margen para los picos de radio.
- Autonomía: 8 h. Con un consumo **supuesto** de 150 mA son 1200 mAh; se propone una celda de 2500 a 3000 mAh. Hay que medir el consumo real.

## 4. Entradas

- 14 *touchproof*: 8 canales, referencia, masa (BIAS) y 4 segundos polos.
- Referencia común por SRB2, que se activa canal a canal y permite mezclar canales monopolares y bipolares. SRB1 no sirve: se conecta a todos a la vez.
- **Por verificar:** a qué polo del canal se conecta SRB2. De ello depende el cableado de todos los electrodos.
- Resistencia serie en cada electrodo, incluido BIAS, calculada para limitar la corriente en caso de fallo.
- Sin filtro paso alto en la placa, para conservar los potenciales lentos.

## 5. Datos

- El ADS1299 y la microSD usan buses separados, para que una escritura lenta no haga perder muestras.
- La sesión se graba en la microSD a la vez que se envía por BLE.
- Cada muestra lleva contador y marca de tiempo; cada paquete, CRC.
- WiFi apagado durante la captura.

## 6. Por decidir

1. Opción de aislamiento (A, B o C).
2. Verificación de SRB2.
3. Modelos concretos de aislador, DC/DC, cargador, elevador y LDO, con precio y stock.
