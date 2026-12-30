# Arquitectura de PinaEEG

**Esquema v0.83. Nada está probado.** Decisión del autor: el equipo funciona siempre con cuatro pilas AA NiMH, que se cargan fuera. El USB es aislado y solo lleva datos. Componentes en [`componentes.md`](componentes.md) y esquema en [`hardware/`](../hardware/README.md).

## 1. Bloques

```text
   LADO DEL PC               ║               LADO PACIENTE
                             ║
 USB de datos ──────── [aislador USB] ─── ESP32-S3 ─── BLE y microSD
 (el PC alimenta solo su lado) ║              │ SPI
                             ║           ADS1299 ── 101 kΩ, protección, 50 kΩ ── electrodos
                             ║              │
                             ║     3,3 V ─┴─ ±2,5 V
                             ║              │
                             ║     interruptor ── 4 pilas AA
```

El equipo no tiene cargador ni conector de carga. Las pilas y la microSD quedan en el lado paciente y no deben ser accesibles durante el uso. Ningún cobre, tornillo ni blindaje cruza la barrera, que es de 8 mm. El aislador ADuM4160BRIZ declara 5 kVrms y 2 MOPP.

## 2. Alimentación

1. **Entrada:** fusible rearmable, protección contra pilas al revés (Q6 y D12) e interruptor que corta toda la corriente.
2. **Pilas agotadas:** U3 apaga el equipo a unos 4,2 V. Solo vuelve a encender al pulsar ARRANQUE (SW4), que también hay que pulsar tras mover el interruptor o cambiar las pilas.
3. **Digital:** 3,3 V con un reductor (U4) a 800 kHz, para no interferir con el muestreo del ADS1299.
4. **Analógico:** 3,85 V con un regulador lineal (U14). De ahí salen −2,5 y +2,5 V, en ese orden y por circuito. La parte digital del ADS1299 usa los mismos +2,5 V a través de R175.
5. **Averías:** si U14 deja pasar toda la tensión, U3 apaga lo analógico. Si los 3,3 V pasan de 3,7 V, U16 apaga todo, aunque el ESP32 puede dañarse antes. Si +2,5 o −2,5 V se pasan, corta U18. Si alguna tensión no se establece en 100 ms, lo apaga el ESP32.
6. **Autonomía:** objetivo de 8 h. Con consumos **supuestos** y pilas de 2000 mAh salen unas 14 h; hay que medirlo.

Una sola masa. Detalle y límites en [`respuestas_v081.md`](../hardware/revision/respuestas_v081.md).

## 3. Entradas

- 12 *touchproof* montados: 8 canales, referencia, masa (BIAS) y 2 segundos polos. Hueco para otros 2.
- Referencia común por SRB2, que se activa canal a canal y permite mezclar canales monopolares y bipolares. SRB1 no sirve: se conecta a todos a la vez.
- El electrodo activo va a INxN y el segundo polo a INxP. Ver `componentes.md`.
- La referencia pasa por un amplificador (U13) antes de SRB2, para rechazar mejor los 50 Hz. Detalle en [`referencia.md`](../hardware/calculos/referencia.md).
- 150 kΩ en cada electrodo (tres resistencias en serie), incluido BIAS, para limitar la corriente en caso de fallo.
- Sin filtro paso alto en la placa, para conservar los potenciales lentos.

## 4. Datos

- El ADS1299 y la microSD usan buses separados, para que una escritura lenta no haga perder muestras.
- La sesión se graba en la microSD a la vez que se envía por BLE. Un corte de pilas es inmediato: grabar de modo que no se pierda la sesión.
- Cada muestra lleva contador y marca de tiempo; cada paquete, CRC.
- WiFi apagado durante la captura.
