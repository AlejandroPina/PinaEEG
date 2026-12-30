# Selección de componentes

**Lista del esquema v0.82.** Precios y existencias consultados el 29 y 30/12/2026; hay que confirmarlos antes de comprar. El detalle del [presupuesto](../hardware/fabricacion/PRESUPUESTO.md) es todavía de la v0.2.

## 1. Componentes principales

| Función | Referencia | Motivo | USD aprox. por placa |
|---|---|---|---|
| ADC EEG | TI ADS1299IPAGR (LCSC C476817) | 8 canales de 24 bits, 0,14 µVrms a 250 SPS y ganancia 24 | 59,6 |
| Microcontrolador | Espressif ESP32-S3-WROOM-1-N16R8 (LCSC C2913202) | BLE y USB propio; 8 MB de PSRAM como búfer para la microSD | 5,4 |
| Aislador USB | Analog Devices ADuM4160**BRIZ** (LCSC C660968) | *Full speed* 12 Mbit/s, 5000 Vrms, 2 MOPP hasta 276 Vrms, 8,7 mm de separación | 12,5 |
| Corte por pilas agotadas y protección | TI TPS3700DDCR (LCSC C33002) | Dos comparadores con referencia propia. Son tres: U16 vigila +3V3 y U18, las tensiones del ADS1299 | 4,2 |
| Pilas al revés | AOS AO4407A (LCSC C16072) y SMAJ12CA (LCSC C908818) | Bloquea y limita el pico | 0,2 |
| Interruptor | XKB SS-12D10L5 (LCSC C319012) | Corta toda la corriente; 3 A en alterna, sin dato en continua | 0,3 |
| 3,3 V digital | TI TPS62933FDRLR (LCSC C5219272) | Reductor de frecuencia fija y ajustable, hasta 30 V | 1,1 |
| Regulador previo analógico | TI TPS7A2401DBVR (LCSC C2693328) | 3,85 V sin ruido de conmutación | 0,2 |
| Interruptores general (U17) y de la parte analógica (U5) | TI TPS22810DBVR (LCSC C205990) | Rampa y descarga; soporta 18 V | 1,0 |
| Inversor | TI LM2664M6X/NOPB (LCSC C108573) | Tensión negativa a partir de VSYS | 0,3 |
| Regulador de −2,5 V | TI TPS72325DBVR (LCSC C69932) | AVSS del ADS1299 | 1,0 |
| Regulador de +2,5 V | TI TPS73225DBVR (LCSC C2758473) | AVDD; quedaban 816 unidades | 1,7 |
| Regulador de 3,0 V del ADS1299 | TI TPS7A2030PDBVR (LCSC C963429) | Separa el ADS1299 de los picos de la radio | 0,3 |
| Amplificador de la referencia | TI OPA387DBVR (LCSC C4366709) | Mejora el rechazo de 50 Hz. Alternativa: OPA376AIDBVR | 1,6 |
| Búfer de lectura | TI SN74LVC2G125DCUR (LCSC C21404) | Datos del ADS1299 hacia el ESP32 | 0,2 |
| Búfer de control | TI SN74LVC244APWR (LCSC C7668) | Desconecta las señales del ADS1299 cuando está apagado | 0,3 |
| Protección ESD de electrodos (4) | TI TPD4E02B04DQAR (LCSC C106794) | Bidireccional, ±3,6 V; fuga máx. 10 nA a ±2,5 V | 1,3 |
| Electrodos (12) | P1 Technologies 36619 | *Touchproof* de 1,5 mm: rojo activos, azul segundo polo, negro REF, verde BIAS | 63,3 |
| Resto | Pasivos, USB-C, microSD, botones y conectores | Ver la [lista de materiales](../hardware/salidas/BOM.csv) | 8 |
| **Total de componentes** | | | **≈ 163** |

No incluye PCB, montaje, portes, IVA, aduanas, pilas, portapilas, caja, cables ni electrodos. Batería propuesta: ver el apartado 4.

**Avisos**

- El aislador previsto al principio, TI ISOUSB111DWR, estaba agotado en TI y DigiKey. Encaja en la misma placa: basta con poner R65 a R68 de 0 Ω.
- La versión ADuM4160**BRWZ** es más fácil de conseguir, pero su separación es de 7,8 mm, por debajo de los 8 mm exigidos.
- El *touchproof* 36619 no admite soldadura por ola, según su plano: se suelda a mano. El 41828 sí la admite y encaja en la misma huella, pero no se ha localizado con existencias.
- Los *touchproof* no se han localizado en LCSC. Hay que preguntar al montador si los compra él o se le envían.
- Usar piezas certificadas no certifica el equipo.

## 2. Cableado de electrodos (verificado en el datasheet)

La figura 18 del [datasheet del ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf) muestra que SRB2 se conecta a **INxP**, canal a canal, y SRB1 a la entrada negativa de todos los canales. Por tanto:

| Señal | Pin |
|---|---|
| Electrodo activo de los canales 1 a 8 | INxN |
| Segundo polo de los canales 1 y 2 (montado), 3 y 4 (preparado), 5 a 8 (puntos internos) | INxP |
| Referencia común | SRB2, a través del amplificador U13 |
| Masa activa | BIASOUT, con resistencia limitadora |

- Monopolar: SRB2 cerrado en ese canal. Bipolar: SRB2 abierto.
- El ADC mide referencia menos electrodo, así que el software debe **invertir el signo**.
- En modo monopolar, el segundo polo de ese canal debe quedar **sin conectar**: SRB2 lo uniría a la referencia de todos los canales. El programa debe avisarlo.
- Canales 3 a 8: la resistencia serie del segundo polo se coloca junto al ADC y **no se monta**. Así la pista vacía no actúa como antena sobre la referencia. Para activar el canal hay que montar la resistencia y el conector.
- Los segundos polos sin *touchproof* no deben ser accesibles desde fuera de la caja.

## 3. Frecuencias de muestreo

| Vía | Frecuencias | Caudal EEG |
|---|---|---|
| BLE | 250, 500 y 1000 Hz | hasta 24 kB/s |
| USB, modo Pina | 250 a 4000 Hz | hasta 96 kB/s |
| USB, por probar | 8000 y 16000 Hz (máximo del ADS1299) | 192 y 384 kB/s |

Son 8 canales × 3 bytes, sin contar cabeceras. A más frecuencia, más ruido y más datos: 250 o 500 Hz bastan para neurofeedback.

## 4. Pilas

- Cuatro AA NiMH comerciales, iguales y cargadas a la vez, en un portapilas Keystone 2478 con cable a J2. Se cargan en un cargador externo.
- **Apagar antes de cambiarlas.** El equipo resiste las pilas al revés según la simulación, pero no se ha probado.
- **Nunca pilas 14500 de litio:** tienen la misma forma y dan casi 17 V entre las cuatro. Rotularlo en la caja.
- Con alcalinas nuevas (6,6 V) funciona según el cálculo, pero la protección contra averías tiene menos margen.
- J2 (JST XH) tiene posición única, pero hay que comprobar la polaridad del cable.

## 5. Por cerrar

1. Fuga de la protección ESD y su efecto en potenciales lentos.
2. Consumo real, y ruido de los convertidores junto al ADS1299.
3. Capacidad del interruptor en corriente continua.
4. Oferta real de fabricación; la actual es una estimación de la v0.2.
