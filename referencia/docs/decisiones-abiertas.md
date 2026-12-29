# Decisiones abiertas y contraste de fuentes

Estado: borrador. La especificación de hardware está en [`architecture.md`](architecture.md). Este documento recoge el README y el documento previo «PinaEEG-8canales» (en adelante, *documento previo*), y señala dónde se contradicen.

## 1. Dominios

```text
   DOMINIO HOST / CARGA        ║        DOMINIO PACIENTE
                               ║
 USB ── CP2102N ── UART ── [ISO7721] ── ESP32 ── SPI ── ADS1299 ── electrodos
                               ║          │                │
 GND_USB                       ║        DGND ─ Net Tie ─ AGND
                               ║          └──── LiPo ──────┘
```

- `GND_USB` no se une nunca a `DGND` ni `AGND`.
- El ISO7721 tiene dos canales en sentidos opuestos: cubre TX y RX, pero no DTR/RTS. El autorreset para programar exigiría más canales aislados; si no, se usan los botones RESET y BOOT.
- La carga de la LiPo no debe crear un camino galvánico host-paciente. Falta decidir cómo se garantiza (D4).

## 2. Alimentación

| Rail | Uso | Requisito |
|---|---|---|
| AVDD – AVSS | ADS1299 analógico | 4,75 a 5,25 V |
| DVDD | ADS1299 digital | 1,8 a 3,6 V |
| 3V3_D | ESP32 | 3,3 V |

El documento previo asigna al ADS1299 un único rail `3V3_A`. **Eso no cumple el requisito de AVDD.** Una LiPo de 3,7 V nominales necesita un elevador seguido de regulación de bajo ruido (5 V, o ±2,5 V).

## 3. Entradas (documento previo)

- Por entrada: conector → TVS → 1 kΩ serie → 4,7 nF a GND (admite 10 nF) → ADS1299.
- Modos: monopolar con SRB2 y bipolar CH+/CH−.
- BIAS: salida activa con 1 kΩ en serie; no se usa como referencia de medida.

## 4. Datos y comandos (documento previo)

- 250 Hz, trama tipo Cyton de 33 bytes: `0xA0`, contador, 8 × 24 bits con signo (MSB primero), 6 bytes AUX a cero y byte final `0xCX`.
- Carga: 33 × 250 = 8250 B/s. A 115200 baudios 8N1 caben 11520 B/s (ocupación ≈ 72 %).
- Un solo transporte activo a la vez.

| Comando | Acción |
|---|---|
| `b` / `s` | Iniciar / parar la transmisión |
| `U` / `W` / `E` / `O` | Salida USB / WiFi / BLE / apagada |
| `m0X` / `m1X` | Canal X a SRB2 / bipolar (`*` = todos) |
| `M?` | Modos en JSON |
| `A` / `J` / `z` | Medir impedancias / leer JSON / cancelar |
| `R` / `v` / `I?` | Reset a valores Cyton / versión / estado en JSON |
| `Nssid,pass\n` | Credenciales WiFi |

## 5. Decisiones abiertas

| Id | Tema | Documento previo | README | Propuesta |
|---|---|---|---|---|
| D1 | USB | USB-C CDC directo, sin aislamiento indicado | CP2102N + ISO7721 | README |
| D2 | MCU | ESP32-S3-WROOM-1 | «ESP32»; la BOM preliminar indica ESP32-WROOM-32E | ESP32-WROOM-32E, coherente con el firmware (Bluetooth clásico) |
| D3 | WiFi | TCP STA | UDP | Por decidir |
| D4 | Alimentación | VBUS o VBAT | LiPo, carga separada de los datos | LiPo; definir el aislamiento de la carga |
| D5 | Rail analógico | 3,3 V | Por revisar | 5 V o ±2,5 V |
| D6 | Electrodo en modo SRB2 | CH+ | — | Verificar en el datasheet: si SRB2 se conmuta a las entradas positivas, el electrodo debe ir a CH− |
| D7 | Persistencia de credenciales WiFi | Solo durante la sesión | NVS/Preferences | Por decidir |
| D8 | Licencia | — | «Código abierto», sin licencia | Por decidir |
| D9 | Comandos | `b`, `s`, `v`… | El firmware usa `START`, `STOP`, `MODE`… | Admitir los de Cyton para ser compatible |

## Fuentes

- [ADS1299, datasheet de TI](https://www.ti.com/lit/gpn/ADS1299)
- [ISO7721, datasheet de TI](https://www.ti.com/lit/pdf/SLLSEP3)
- [Formato de datos de OpenBCI Cyton](https://docs.openbci.com/Cyton/CytonDataFormat/)
