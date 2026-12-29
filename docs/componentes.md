# Selección de componentes

**Lista para presupuesto (v0.2).** Precios y existencias consultados el 29/12/2026; hay que confirmarlos antes de comprar. Detalle completo en el [presupuesto](../hardware/fabricacion/PRESUPUESTO.md).

## 1. Componentes principales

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
| Resto | Pasivos, USB-C, microSD, botones y conectores | Ver la [lista de materiales](../hardware/salidas/BOM.csv) | 7 |
| **Total de componentes** | | | **≈ 199** |

No incluye PCB, montaje, portes, IVA, aduanas, batería, caja, cables ni electrodos. La batería será una LiPo de 2500 a 3000 mAh con protección propia.

**Avisos**

- El aislador previsto al principio, TI ISOUSB111DWR, estaba agotado en TI y DigiKey. Encaja en la misma placa: basta con poner R65 a R68 de 0 Ω.
- La versión ADuM4160**BRWZ** es más fácil de conseguir, pero su separación es de 7,8 mm, por debajo de los 8 mm exigidos.
- El regulador de 5 V pasa al encapsulado X2SON de 1 × 1 mm, porque el SOT-23 estaba agotado.
- El *touchproof* 36619 no admite soldadura por ola, según su plano: se suelda a mano. El 41828 sí la admite y encaja en la misma huella, pero no se ha localizado con existencias.
- El DC/DC y los conectores no se han localizado en LCSC. Hay que preguntar al montador si los compra él o se le envían.
- Usar piezas certificadas no certifica el equipo.

## 2. Cableado de electrodos (verificado en el datasheet)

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

## 3. Frecuencias de muestreo

| Vía | Frecuencias | Caudal EEG |
|---|---|---|
| BLE | 250, 500 y 1000 Hz | hasta 24 kB/s |
| USB, modo Pina | 250 a 4000 Hz | hasta 96 kB/s |
| USB, por probar | 8000 y 16000 Hz (máximo del ADS1299) | 192 y 384 kB/s |

Son 8 canales × 3 bytes, sin contar cabeceras. A más frecuencia, más ruido y más datos: 250 o 500 Hz bastan para neurofeedback.

## 4. Balance de potencia por USB

El DC/DC entrega 5 V y 600 mA, pero la entrada del cargador se limita a unos 324 mA para no pasar de los 500 mA de un puerto USB normal. Con 150 mA **supuestos** para el equipo, quedan unos 190 mA para cargar mientras se usa: una celda de 2500 mAh tardaría más de 13 horas y el temporizador del cargador podría cortar antes. Con el equipo apagado, unas 8 horas. Lo práctico es cargar con el equipo apagado.

## 5. Por cerrar

1. Fuga de la protección ESD y su efecto en potenciales lentos.
2. Resistencias serie según la corriente de fallo admisible.
3. Consumo real y ruido de los convertidores junto al ADS1299.
4. Oferta real de fabricación; la actual es una estimación.
