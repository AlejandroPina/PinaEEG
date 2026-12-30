# Selección de componentes

**Lista del esquema v0.6.** Precios y existencias consultados el 29 y 30/12/2026; hay que confirmarlos antes de comprar. El detalle del [presupuesto](../hardware/fabricacion/PRESUPUESTO.md) es todavía de la v0.2.

## 1. Componentes principales

| Función | Referencia | Motivo | USD aprox. por placa |
|---|---|---|---|
| ADC EEG | TI ADS1299IPAGR (LCSC C476817) | 8 canales de 24 bits, 0,14 µVrms a 250 SPS y ganancia 24 | 59,6 |
| Microcontrolador | Espressif ESP32-S3-WROOM-1-N16R8 (LCSC C2913202) | BLE y USB propio; 8 MB de PSRAM como búfer para la microSD | 5,4 |
| Aislador USB | Analog Devices ADuM4160**BRIZ** (LCSC C660968) | *Full speed* 12 Mbit/s, 5000 Vrms, 2 MOPP hasta 276 Vrms, 8,7 mm de separación | 12,5 |
| DC/DC aislado, solo para cargar | Traco TRV 2-0511M (LCSC C5966504) | 5 V a 5 V, 2 W, 5 kVAC, 2 × MOPP, fuga máx. 2 µA, 20 pF máx. Sustituye al THM 3-0511WI (46,8 USD) | 23,4 |
| Cargador | TI BQ24074RGTR (LCSC C54313) | Carga la LiPo y da paso a la batería | 2,0 |
| Medida de batería | Divisor de 2 × 1 MΩ al ADC del ESP32-S3 | Nivel aproximado, sin chip dedicado | 0,1 |
| 3,3 V digital | TI TPS63802DLAR (LCSC C2845237) | Reductor-elevador: mantiene 3,3 V en todo el rango de la LiPo | 0,9 |
| Interruptor de la parte analógica | TI TPS22918DBVR (LCSC C131941) | Enciende con rampa y descarga al apagar | 0,4 |
| Inversor | TI LM2664M6X/NOPB (LCSC C108573) | Tensión negativa a partir de la batería | 0,3 |
| Regulador de −2,5 V | TI TPS72325DBVR (LCSC C69932) | AVSS del ADS1299 | 1,0 |
| Regulador de +2,5 V | TI TPS73225DBVR (LCSC C2758473) | AVDD; quedaban 816 unidades | 1,7 |
| Regulador de 3,0 V del ADS1299 | TI TPS7A2030PDBVR (LCSC C963429) | Separa el ADS1299 de los picos de la radio | 0,3 |
| Amplificador de la referencia | TI OPA387DBVR (LCSC C4366709) | Mejora el rechazo de 50 Hz. Alternativa: OPA376AIDBVR | 1,6 |
| Búfer de control | TI SN74LVC244APWR (LCSC C7668) | Desconecta las señales del ADS1299 cuando está apagado | 0,3 |
| Protección ESD de electrodos (4) | TI TPD4E02B04DQAR (LCSC C106794) | Bidireccional, ±3,6 V; fuga máx. 10 nA a ±2,5 V | 1,3 |
| Electrodos (12) | P1 Technologies 36619 | *Touchproof* de 1,5 mm: rojo activos, azul segundo polo, negro REF, verde BIAS | 63,3 |
| Resto | Pasivos, USB-C, microSD, botones y conectores | Ver la [lista de materiales](../hardware/salidas/BOM.csv) | 7 |
| **Total de componentes** | | | **≈ 185** |

No incluye PCB, montaje, portes, IVA, aduanas, batería, caja, cables ni electrodos. Batería propuesta: ver el apartado 4.

**Avisos**

- El aislador previsto al principio, TI ISOUSB111DWR, estaba agotado en TI y DigiKey. Encaja en la misma placa: basta con poner R65 a R68 de 0 Ω.
- La versión ADuM4160**BRWZ** es más fácil de conseguir, pero su separación es de 7,8 mm, por debajo de los 8 mm exigidos.
- El *touchproof* 36619 no admite soldadura por ola, según su plano: se suelda a mano. El 41828 sí la admite y encaja en la misma huella, pero no se ha localizado con existencias.
- Del DC/DC solo había 1 unidad en LCSC, y los conectores no se han localizado allí. Hay que preguntar al montador si los compra él o se le envían.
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

- Del optoacoplador VOL618A-3T solo había 18 en LCSC: basta para el prototipo, no para una tanda.

## 4. Carga

Con el equipo siempre apagado al cargar, los 324 mA de la entrada del cargador van a la batería: una batería de 2400 mAh tarda unas 8 horas o algo más, cerca del tiempo máximo del cargador (9,1 h). Una de 3000 mAh podría no completarse. El puerto pide unos 410 mA (estimado).

El TRV 2-0511M necesita 4,5 V. Con un cable largo o un puerto flojo puede no llegar: comprobarlo en el prototipo.

**Batería propuesta (sin comprar):** [LP503759 2P](https://www.lipobattery.us/iec62133-certified-lipo-battery-pack-lp503759-2p-3-7v-2400mah-8-88wh-with-protection-circuit-and-wires-50mm-and-10k-ntc-and-jst-phr-3/) de LiPol. Según su [ficha](https://www.lipobattery.us/wp-content/uploads/2022/05/LP503759-2P-2400mAh-with-JST-PHR-3.pdf): 2400 mAh, protección propia (4 a 4,5 A), NTC de 10 kΩ B3435, conector JST PHR-3 e IEC 62133-2:2017. Pedido mínimo de 5 unidades; sin precio publicado.

- **Pedir al vendedor antes de comprar:** plano del conector con la posición de cada cable, certificados IEC 62133 y UN 38.3, y precio.
- **Temperatura:** la batería pide cargarse entre 10 y 45 °C, pero con su NTC el cargador lo permite entre unos 0,5 y 51 °C. No se arregla añadiendo resistencias. Indicarlo en el manual o elegir una batería que admita 0 a 45 °C.
- **Cambio:** apagar, quitar el USB de carga y esperar 10 segundos antes de poner la otra. No se ha encontrado cuántas conexiones aguanta el JST PH.

**Protección contra batería al revés:** Q6 (AO3401A) solo deja pasar corriente con la polaridad correcta; R102 descarga el circuito al quitarla y D11 protege la entrada del NTC. En la simulación protege si la tensión interna ha bajado de 0,5 V. **No protege si se conecta al revés justo después de quitar la otra:** el cargador vería unos -4 V y podría estropearse. Por eso siguen siendo necesarios el conector polarizado y la espera. Casos en [`casos_bateria.py`](../hardware/calculos/simulacion/casos_bateria.py).

## 5. Por cerrar

0. Confirmar la batería y la polaridad de su conector.
1. Fuga de la protección ESD y su efecto en potenciales lentos.
2. Resistencias serie según la corriente de fallo admisible.
3. Consumo real y ruido de los convertidores junto al ADS1299.
4. Oferta real de fabricación; la actual es una estimación.
