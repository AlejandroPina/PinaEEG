# Arquitectura de PinaEEG

**Aprobado:** aislamiento integrado de datos y alimentación (opción A). El resto es propuesta y nada está probado. Componentes en [`componentes.md`](componentes.md) y esquema en [`hardware/`](../hardware/README.md).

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
                         ║          └── ±2,5 V analógico y 3,0 V del ADC
                         ║                 │
                         ║              ADS1299 ── protección y RC ── 12 touchproof (+2)
```

## 2. Una sola barrera de aislamiento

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

## 3. Alimentación

- Analógico: ±2,5 V, como en OpenBCI Cyton. Un inversor y dos reguladores, que se encienden en orden por circuito. Detalle en [`simple.md`](../hardware/calculos/simulacion/simple.md).
- Digital: 3,3 V en todo el rango de la LiPo, con margen para los picos de radio. La parte digital del ADS1299 tiene sus propios 3,0 V.
- Las masas analógica y digital se unen en un solo punto (NT1).
- Autonomía: 8 h. Con un consumo **supuesto** de 150 mA son 1200 mAh; se propone una celda de 2500 a 3000 mAh. Hay que medir el consumo real.

## 4. Entradas

- 12 *touchproof* montados: 8 canales, referencia, masa (BIAS) y 2 segundos polos. Hueco para otros 2.
- Referencia común por SRB2, que se activa canal a canal y permite mezclar canales monopolares y bipolares. SRB1 no sirve: se conecta a todos a la vez.
- SRB2 se conecta al polo positivo (INxP): el electrodo activo va a INxN y el segundo polo a INxP. Ver `componentes.md`.
- La referencia pasa por un amplificador (U13) antes de llegar a SRB2, para rechazar mejor los 50 Hz. Detalle en [`referencia.md`](../hardware/calculos/referencia.md).
- Resistencia serie en cada electrodo, incluido BIAS, calculada para limitar la corriente en caso de fallo.
- Sin filtro paso alto en la placa, para conservar los potenciales lentos.

## 5. Datos

- El ADS1299 y la microSD usan buses separados, para que una escritura lenta no haga perder muestras.
- La sesión se graba en la microSD a la vez que se envía por BLE.
- Cada muestra lleva contador y marca de tiempo; cada paquete, CRC.
- WiFi apagado durante la captura.

## 6. Por decidir

1. Puntos pendientes de `componentes.md` y `hardware/README.md`. El principal es la corriente de fallo en los electrodos.
