# Arquitectura de PinaEEG

**Regla del autor:** se mide siempre con batería. Un USB para datos, aislado, y otro solo para cargar. Con el de carga conectado, el equipo no funciona. El resto es propuesta y nada está probado. Componentes en [`componentes.md`](componentes.md) y esquema en [`hardware/`](../hardware/README.md).

## 1. Bloques

```text
   LADO EXTERNO              ║               LADO PACIENTE
                             ║
 USB de datos ──────── [aislador USB] ─── ESP32-S3 ─── BLE y microSD
 (el PC alimenta solo su lado) ║              │ SPI
                             ║           ADS1299 ── 75 kΩ, protección, 75 kΩ ── electrodos
                             ║              │
                             ║     3,3 V, ±2,5 V y 3,0 V
                             ║              │ (se apagan si hay tensión de carga)
 USB de carga ──────── [DC/DC aislado] ─ cargador ─ LiPo
```

## 2. Dos USB y bloqueo de carga

| Qué está enchufado | Qué ocurre |
|---|---|
| Nada | Funciona con batería y Bluetooth |
| USB de datos | Funciona con batería; los datos pasan por el aislador. No carga |
| USB de carga | Solo carga. Todo lo demás queda apagado |
| Los dos | Solo carga |
| Un cargador en el USB de datos | No pasa nada: ese puerto no alimenta el equipo |

El bloqueo es por circuito y no depende del programa. U14, un optoacoplador, mira directamente la tensión del conector de carga, antes del fusible, y apaga los 3,3 V. Q4 hace lo mismo desde la salida del DC/DC, y Q5 apaga por separado la alimentación analógica. Si se avería una pieza cualquiera (F2, PS1, U14, Q4 o Q5), la medida sigue parada. Un cable de carga enchufado sin tensión no se detecta. El ESP32 recibe además `~PGOOD`.

**El bloqueo no desconecta los electrodos.** Si alguien carga con ellos puestos, lo que lo separa del cargador es el DC/DC aislado. Por eso se conserva, aunque el equipo no funcione al cargar.

Condiciones:

- Ningún cobre, blindaje, tornillo ni conector cruza la barrera. Son tres zonas: PC, cargador y paciente; 8 mm entre cada externa y la del paciente. Las dos externas tampoco comparten masa.
- Aislador de datos: ADuM4160BRIZ, 5 kVrms y 2 MOPP. DC/DC: TRV 2-0511M, 5 kVAC, 2 MOPP y fuga máxima de 2 µA. Optoacoplador: VOL618A, 5 kVrms y 8 mm; su ficha no declara MOPP.
- La microSD y la batería quedan en el lado paciente y no son accesibles durante el uso.
- Rotular claramente los dos USB en la caja.
- Al enchufar el cargador el corte es inmediato, igual que con el interruptor: el programa debe grabar en la microSD de forma que un corte no estropee la sesión.

## 3. Alimentación

- Analógico: ±2,5 V, como en OpenBCI Cyton. Un inversor y dos reguladores, que se encienden en orden por circuito. Detalle en [`simple.md`](../hardware/calculos/simulacion/simple.md).
- Digital: 3,3 V en todo el rango de la LiPo, con margen para los picos de radio. La parte digital del ADS1299 tiene sus propios 3,0 V.
- Las masas analógica y digital se unen en un solo punto (NT1).
- Autonomía: 8 h, solo con batería: ya no se puede medir con powerbank. Con un consumo **supuesto** de 150 mA son 1200 mAh; se propone una batería de 2400 mAh con conector, que se cambia abriendo una tapa (ver [`componentes.md`](componentes.md)). Hay que medir el consumo real.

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
