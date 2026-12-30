# Revisión independiente del esquema v0.6 de un EEG de 8 canales

## Tu encargo

Eres ingeniero de hardware con experiencia en EEG, electrónica analógica de bajo ruido y seguridad eléctrica. **Busca errores: no confirmes el diseño.** El autor no puede permitirse repetir la placa y el diseño lo ha hecho otra IA, que ya cometió fallos importantes. No des nada por bueno porque lo afirme este texto.

Reglas:

1. Comprueba las conexiones del anexo B **patilla a patilla con las fichas de los fabricantes**. Empieza por U8, U2, U3, U4, U5, U6, U7, U11, U12, U13, PS1, U14, Q2 a Q6 y los diodos.
2. Para cada fallo da: gravedad (impide fabricar, importante, menor), componente y patilla, por qué falla con cálculo o página de la ficha, y el cambio mínimo.
3. Separa **comprobado en ficha**, **calculado** y **opinión**. Si no puedes abrir una ficha, dilo. No inventes datos ni patillas.
4. No propongas rediseños por preferencia. Solo si lo actual no funciona o no es seguro.
5. Termina con un veredicto: pasar a placa, pasar tras corregir (lista) o rediseñar; y con lo que no has podido comprobar.

## Qué es

- EEG de mesa, código abierto, 8 canales, sin uso médico (neurofeedback e investigación). También potenciales corticales lentos, ERP y EMG.
- Se usará con personas, pero solo después de las pruebas de banco. La venta inicial sería con marcado CE, sin certificación médica.
- No hay placa de esta versión, ni firmware, ni medidas. Todo lo que sigue es cálculo o simulación con un modelo propio.

## Reglas de alimentación, fijadas por el autor

- Se mide siempre con batería (LiPo de 1 celda, con protección y NTC de 10 kΩ).
- **USB de datos (J1):** aislado por U2. No alimenta ni carga el equipo.
- **USB de carga (J7):** otro conector, aislado por PS1. **Con tensión en él, el equipo no puede funcionar.**
- Bloqueo por circuito: U14 (optoacoplador) mira `VBUS_CHG` antes de F2 y baja `PWR_EN`, que apaga U4 (3,3 V). Desde `V_ISO`, Q4 hace lo mismo y Q5 baja `AN_ON`, que apaga U5 (toda la parte analógica).
- La carga sigue aislada porque el bloqueo no desconecta los electrodos.
- Tres zonas: PC (`GND_USB`), cargador (`GND_CHG`) y paciente (`GND`, `GNDA`). `GND` y `GNDA` se unen en NT1.
- **Batería propuesta:** pack LP503759 2P de LiPol, 2400 mAh, con protección, NTC 10 kΩ B3435 y conector JST PHR-3. Se cambia abriendo una tapa. La polaridad del conector no está confirmada por el vendedor.
- **Batería al revés:** Q6 (AO3401A) entre J2 y `VBAT`, R101 en puerta, R102 descarga `VBAT` y D11 protege TS. Simulado: protege si `VBAT` ha bajado de 0,5 V. **No protege** si se conecta al revés con `VBAT` aún cargado. Se confía en que U3 deja de cargar sin NTC; no está confirmado si aun así inyecta la corriente de detección de cortocircuito.

## Alimentación del ADS1299

VSYS -> U5 (interruptor) -> VANA -> U11 (inversor) -> U12 (-2,5 V = AVSS); VANA -> U6 (+2,5 V = AVDD); VANA -> U7 (3,0 V = DVDD y U10).

- Orden por circuito: -2,5 V, luego +2,5 V (permiso con Q2 y Q3) y por último 3,0 V (divisor R87/R88).
- Simulado: margen de U12 de 0,54 V con VSYS de 3,5 V en el peor caso supuesto del inversor. Por debajo de 3,5 V el programa debe parar la medida.
- Punto justo: AVDD baja a -0,29 V al encender; U6 admite -0,3 V.
- Con U6 o U12 en corto, el ADS1299 supera sus límites (unos 6,7 V). Se acepta que se estropee: a la persona la protegen las resistencias.

## Entradas, referencia y BIAS

- En cada electrodo, REF y BIAS: 75 kΩ (1206), protector D1 a D4 y otros 75 kΩ.
- Electrodo activo en INxN; segundo polo en INxP; referencia común por SRB2 a través de U13 (seguidor). El programa invierte el signo.
- Ruido calculado con dos resistencias de 150 kΩ, seguidor y ADC: 0,60 µVrms en 65 Hz. Rechazo de 50 Hz sin BIAS, con electrodos de 5 a 50 kΩ: mediana de 70 dB y 61 dB en el 5 % peor. Simulación del autor.
- BIAS: 150 kΩ en serie, 100 nF y 1 MΩ. Margen de fase calculado: 62° en uso previsto, 30° en casos extremos.

## Corriente por la persona

- Con el ADS1299 averiado (5,6 V entre patillas), 35 µA como máximo por un electrodo; si además hay un regulador en corto, 46 µA. Cuerpo de 0 Ω.
- Con un protector en corto y el ADS1299 averiado, 32 µA.
- Sumando seis electrodos contra seis, 113 y 149 µA.
- Interpretación del autor: la tabla 3 de IEC 60601-1:2005 fija para la corriente auxiliar 10 µA en uso normal y 50 µA con una avería, en continua, medidos entre una conexión y todas las demás juntas (8.7.4.8). Por eso compara 35 y 46 µA con 50. **Comprueba esa lectura y si la edición vigente la cambia.**

## Preguntas concretas

1. ¿El bloqueo de carga cumple su función en todos los casos: arranque, cable flojo, `V_ISO` lenta, batería agotada, los dos USB puestos, y F2, PS1, U14, Q4 o Q5 averiados? ¿Hay algún camino que alimente el equipo mientras carga?
2. ¿Es correcto U2 con su lado paciente a 3,3 V de la batería (VBUS2 y V3P3V2 unidos) y `USB_PIN` con 10 kΩ a 3,3 V y a un GPIO en drenador abierto? ¿Qué pasa con el PC conectado y el equipo apagado, y al revés?
3. ¿Hay corriente que entre por patillas de piezas sin alimentar (U8, U9, U10, U2, U3) al apagar, al bloquear o al encender?
4. ¿U3 está bien configurado para una batería de 2400 mAh con 324 mA de entrada (R3 a R6, EN1, EN2, CE, TS)? ¿Basta PS1 con 4,5 V mínimos de entrada?
5. ¿Los 150 kΩ son una decisión razonable frente a los 2,2 kΩ de OpenBCI Cyton, contando ruido, rechazo de red, corrientes de polarización de U8 y U13 y fugas de D1 a D4 para potenciales lentos?
6. ¿Es estable U13 con R90 y la carga de SRB2? ¿Su conmutación interna puede ensuciar el EEG?
7. ¿El lazo de BIAS es estable con cuerpo, cables y 150 kΩ? ¿Es correcto dejar BIASREF sin conectar con la referencia interna?
8. ¿U11 o U4 pueden dejar mezclas dentro del EEG con el modulador del ADS1299 a 1,024 MHz?
9. ¿Unirías GND y GNDA en un solo plano o en NT1? Indica por dónde vuelve cada corriente.
10. ¿Funciona la protección contra batería al revés (Q6, R101, R102, D11) en todos los casos? Mira U3 sin batería, con el NTC desconectado y con cargador presente. ¿Hay una solución sencilla que proteja también con `VBAT` cargado? ¿Q6 permite recuperar una batería cuyo protector se ha abierto por descarga?
11. U3 permite cargar entre unos 0,5 y 51 °C con este NTC, y la ficha de la batería pide 10 a 45 °C. ¿Es aceptable a 0,14C o hay que cambiar algo?
12. ¿Qué falla para el marcado CE de un equipo no médico con Bluetooth y batería?
13. ¿Qué error grave crees que se nos ha pasado?

## Anexo A. Valores

- 4.7u 25V: C1, C22, C90
- 1u: C2, C4, C7, C9, C52, C53, C55, C58, C60, C62, C64, C66, C73, C86
- 100n: C3, C5, C8, C10, C13, C54, C57, C59, C61, C63, C65, C68, C70, C71, C87, C88, C91
- 10u 25V: C6
- 10u: C11, C12, C14, C17, C56, C69, C74, C75, C76, C81, C83, C84
- 22u: C15, C16, C67, C79, C80
- 47p C0G 5%: C31, C32, C33, C34, C35, C36, C37, C38
- por ajustar [SIN MONTAR]: C41, C42, C43, C44, C45, C46, C47, C48
- 15p C0G 5%: C49
- 100n C0G: C50
- 100u 6.3V: C51
- 1n: C72, C85
- 2.2u 25V: C77
- 10n: C78, C82
- 1p C0G [SIN MONTAR]: C89
- 100u 25V [SIN MONTAR]: C92
- TPD4E02B04DQA: D1, D2, D3, D4
- verde: D5, D10
- B5819W: D6, D7, D8, D9
- BAT54C: D11
- 1A PTC: F1, F2
- USB-C: J1, J7
- LiPo con NTC: J2
- microSD: J3
- Depuracion (interno) [SIN MONTAR]: J4
- Marcas ERP (interno, requiere aislador) [SIN MONTAR]: J5
- Fuente externa +-2,5 V [SIN MONTAR]: J6
- CH1: J11
- CH2: J12
- CH3: J13
- CH4: J14
- CH5: J15
- CH6: J16
- CH7: J17
- CH8: J18
- REF: J19
- BIAS: J20
- CH1+ (bipolar): J21
- CH2+ (bipolar): J22
- CH3+ (bipolar) [SIN MONTAR]: J23
- CH4+ (bipolar) [SIN MONTAR]: J24
- 470n 7.5A: L1
- AGND-DGND: NT1
- TRV 2-0511M: PS1
- MMBT3904: Q2, Q4, Q5
- MMBT3906: Q3
- AO3401A: Q6
- 5.1k: R1, R2, R98, R99
- 4.7k 1%: R3
- 2.2k 1%: R4, R72, R77, R80, R89, R97, R100
- 3k 1%: R5
- 68k 1%: R6
- 10k [SIN MONTAR]: R7
- 100k: R8, R17, R53, R81, R84, R91
- 1M 1%: R10, R11
- 511k 1%: R12
- 91k 1%: R13
- 1M: R14, R41
- 10k: R18, R42, R43, R44, R45, R46, R47, R48, R49, R50, R51, R52, R58, R59, R60, R61, R62, R63, R69, R70, R71, R85, R87, R88, R92, R93, R94, R95, R101
- 220: R19, R20, R90
- 75k 0.1%: R21, R22, R23, R24, R25, R26, R27, R28, R31, R32, R39, R40, R121, R122, R123, R124, R125, R126, R127, R128, R131, R132, R139, R140
- 75k 0.1% [SIN MONTAR]: R33, R34, R133, R134
- 150k 0.1% [SIN MONTAR]: R35, R36, R37, R38
- 1k: R54, R74, R96
- 33: R55, R56, R57, R64
- 24 1%: R65, R66, R67, R68
- 4.7: R73, R75
- 0: R76, R79
- 10: R78
- 56k: R82
- 47k: R83, R102
- 27k: R86
- ENCENDIDO: SW1
- RESET: SW2
- BOOT: SW3
- CH5+: TP5
- CH6+: TP6
- CH7+: TP7
- CH8+: TP8
- VSYS: TP9
- VANA: TP10
- VNEG: TP11
- VNEG_F: TP12
- VPOS_IN: TP13
- N2V5_REG: TP14
- P2V5_REG: TP15
- -2V5A: TP16
- +2V5A: TP17
- ADS_DVDD: TP18
- GNDA: TP19, TP20
- GND: TP21, TP22
- REF_BUF: TP23
- USBLC6-2SC6: U1
- ADuM4160BRIZ: U2
- BQ24074RGT: U3
- TPS63802DLA: U4
- TPS22918DBV: U5
- TPS73225DBV: U6
- TPS7A2030PDBVR: U7
- ADS1299IPAG: U8
- ESP32-S3-WROOM-1-N16R8: U9
- SN74LVC244A: U10
- LM2664M6: U11
- TPS72325DBV: U12
- OPA387DBV: U13
- VOL618A-3: U14

## Anexo B. Todas las conexiones

Formato: red: componente.patilla(función).

```text
+2V5A: C58.1, C59.1, C60.1, C61.1, C62.1, C63.1, C84.1, C87.1, D8.1(K), J6.1(Pin_1), R79.2, R80.1, R87.1, TP17.1, U8.19(AVDD), U8.21(AVDD), U8.22(AVDD), U8.54(AVDD1), U8.56(AVDD), U8.59(AVDD), U13.5(V+)
+3V3: C9.1, C10.1, C15.1, C16.1, C67.1, C68.1, C69.1, C70.1, J3.4(VDD), J5.1(Pin_1), R8.2, R12.1, R51.1, R52.1, R58.1, R59.1, R60.1, R61.1, R62.1, R63.1, R71.1, U2.13(SPD), U2.14(V3P3V2), U2.16(VBUS2), U4.6(VOUT), U9.2(3V3)
-2V5A: C51.2, C52.2, C53.2, C54.2, C55.2, C56.2, C57.2, C58.2, C59.2, C60.2, C61.2, C62.2, C63.2, C80.2, C88.2, D6.2(A), J6.3(Pin_3), Q2.2(E), R76.2, R77.2, R82.2, TP16.1, U8.20(AVSS), U8.23(AVSS), U8.25(VREFN), U8.32(AVSS), U8.53(AVSS1), U8.57(AVSS), U8.58(AVSS), U13.2(V-)
ADS_CLK: R46.1, U8.37(CLK)
ADS_CLKSEL: R18.2, U8.52(CLKSEL)
ADS_DVDD: C22.1, C64.1, C65.1, C71.1, D9.2(A), R18.1, R89.1, TP18.1, U7.5(OUT), U8.48(DVDD), U8.50(DVDD), U10.20(VCC)
ADS_MISO: R19.1, U8.43(DOUT)
ADS_MOSI: R56.2, U8.34(DIN)
ADS_SCLK: R55.2, U8.40(SCLK)
ADS_START: U8.38(START), U10.12(1Y3)
AN_EN: R17.1, R96.1, U9.10(IO17)
AN_ON: Q5.3(C), R96.2, U5.3(ON)
BAT_G: Q6.1(G), R101.1
BAT_IN: J2.1(Pin_1), Q6.3(D)
BB_L1: L1.1, U4.9(L1)
BB_L2: L1.2, U4.7(L2)
BIASINV: C50.2, R41.2, U8.61(BIASINV)
BIASOUT: C50.1, R40.1, R41.1, U8.62(BIASIN), U8.63(BIASOUT)
BLK_B1: Q4.1(B), R92.2, R93.1
BLK_B2: Q5.1(B), R94.2, R95.1
BQ_ILIM: R3.1, U3.12(ILIM)
BQ_ISET: R4.1, U3.16(ISET)
BQ_ITERM: R5.1, U3.15(ITERM)
BQ_TMR: R6.1, U3.14(TMR)
BQ_TS: D11.3, J2.2(Pin_2), R7.1, U3.1(TS)
BUF_CS: R57.1, U10.14(1Y2)
BUF_MOSI: R56.1, U10.16(1Y1)
BUF_SCLK: R55.1, U10.18(1Y0)
CC1: J1.A5(CC1), R1.1
CC2: J1.B5(CC2), R2.1
CHG_CC1: J7.A5(CC1), R98.1
CHG_CC2: J7.B5(CC2), R99.1
DIG_EN: R87.2, R88.1, U7.3(EN)
E1N: J11.1(E), R121.1
E1P: J21.1(E), R131.1
E2N: J12.1(E), R122.1
E2P: J22.1(E), R132.1
E3N: J13.1(E), R123.1
E3P: J23.1(E), R133.1
E4N: J14.1(E), R124.1
E4P: J24.1(E), R134.1
E5N: J15.1(E), R125.1
E5P: R35.1, TP5.1
E6N: J16.1(E), R126.1
E6P: R36.1, TP6.1
E7N: J17.1(E), R127.1
E7P: R37.1, TP7.1
E8N: J18.1(E), R128.1
E8P: R38.1, TP8.1
ESP_BOOT: R52.2, SW3.1, U9.27(IO0)
ESP_CS: R50.1, U9.18(IO10), U10.6(1A2)
ESP_DN: R67.2, U9.13(USB_D-)
ESP_DP: R68.2, U9.14(USB_D+)
ESP_EN: C66.1, R51.2, SW2.1, U9.3(EN)
ESP_MISO: R19.2, U9.21(IO13)
ESP_MOSI: R70.1, U9.19(IO11), U10.4(1A1)
ESP_SCLK: R69.1, U9.20(IO12), U10.2(1A0)
ESP_START: R47.1, U9.17(IO9), U10.8(1A3)
E_BIAS: J20.1(E), R140.2
E_REF: J19.1(E), R139.1
FB_3V3: R12.2, R13.1, U4.4(FB)
GND: C6.2, C7.2, C8.2, C9.2, C10.2, C11.2, C12.2, C13.2, C14.2, C15.2, C16.2, C17.2, C22.2, C64.2, C65.2, C66.2, C67.2, C68.2, C69.2, C70.2, C71.2, C72.2, C73.2, C74.2, C76.1, C86.2, D5.1(K), D11.1, D11.2, J2.3(Pin_3), J3.6(VSS), J3.9(DET_B), J3.SH(SHIELD), J4.4(Pin_4), J5.3(Pin_3), NT1.2, PS1.7(-VOUT), Q4.2(E), Q5.2(E), R3.2, R4.2, R5.2, R6.2, R7.2, R11.2, R13.2, R14.2, R17.2, R42.2, R43.2, R44.2, R45.2, R46.2, R47.2, R48.2, R49.2, R50.2, R53.2, R69.2, R70.2, R88.2, R89.2, R93.2, R95.2, R101.2, R102.2, SW1.3, SW2.2, SW3.2, TP21.1, TP22.1, U2.15(GND2), U2.9(GND2), U3.17(VSS), U3.4(~{CE}), U3.6(EN1), U3.8(VSS), U4.3(AGND), U4.8(GND), U5.2(GND), U7.2(GND), U8.31(RESV1), U8.33(DGND), U8.41(DAISY_IN), U8.49(DGND), U8.51(DGND), U9.1(GND), U9.40(GND), U9.41(GND), U10.1(1OE), U10.10(GND), U10.11(2A3), U10.13(2A2), U10.19(2OE), U11.1(GND), U14.3(E)
GNDA: C41.2, C42.2, C43.2, C44.2, C45.2, C46.2, C47.2, C48.2, C49.2, C77.1, C78.2, C79.1, C80.1, C81.2, C82.2, C83.2, C84.2, C85.2, C87.2, C88.1, D1.3(G), D1.8(G), D2.3(G), D2.8(G), D3.3(G), D3.8(G), D4.3(G), D4.8(G), D6.1(K), D8.2(A), J6.2(Pin_2), NT1.1, R77.1, R80.2, R81.1, R86.2, TP19.1, TP20.1, U6.2(GND), U12.1(GND)
GND_CHG: C90.2, C91.2, C92.2, J7.A1(GND), J7.A12(GND), J7.B1(GND), J7.B12(GND), J7.SH(SHIELD), PS1.2(-VIN), R98.2, R99.2, U14.2(K)
GND_USB: C1.2, C2.2, C3.2, C4.2, C5.2, J1.A1(GND), J1.A12(GND), J1.B1(GND), J1.B12(GND), J1.SH(SHIELD), R1.2, R2.2, U1.2(GND), U2.2(GND1), U2.8(GND1)
GPIO1: C89.1, R42.1, U8.42(GPIO1)
GPIO2: R43.1, U8.44(GPIO2)
GPIO3: R44.1, U8.45(GPIO3)
GPIO4: R45.1, U8.46(GPIO4)
IN1N: C31.1, C41.1, R21.2, U8.15(IN1N)
IN1P: C31.2, R31.2, U8.16(IN1P)
IN2N: C32.1, C42.1, R22.2, U8.13(IN2N)
IN2P: C32.2, R32.2, U8.14(IN2P)
IN3N: C33.1, C43.1, R23.2, U8.11(IN3N)
IN3P: C33.2, R33.2, U8.12(IN3P)
IN4N: C34.1, C44.1, R24.2, U8.9(IN4N)
IN4P: C34.2, R34.2, U8.10(IN4P)
IN5N: C35.1, C45.1, R25.2, U8.7(IN5N)
IN5P: C35.2, R35.2, U8.8(IN5P)
IN6N: C36.1, C46.1, R26.2, U8.5(IN6N)
IN6P: C36.2, R36.2, U8.6(IN6P)
IN7N: C37.1, C47.1, R27.2, U8.3(IN7N)
IN7P: C37.2, R37.2, U8.4(IN7P)
IN8N: C38.1, C48.1, R28.2, U8.1(IN8N)
IN8P: C38.2, R38.2, U8.2(IN8P)
INV_CM: C75.2, U11.3(CAP-)
INV_CP: C75.1, U11.6(CAP+)
INV_IN: C74.1, R73.2, R74.1, U11.5(V+)
INV_SD: R74.2, U11.4(SD)
ISO_3V3_1: C4.1, C5.1, U2.3(V3P3V1), U2.4(PDEN), U2.5(SPU)
ISO_DDN: R67.1, U2.11(DD-)
ISO_DDP: R68.1, U2.10(DD+)
ISO_UDN: R65.2, U2.6(UD-)
ISO_UDP: R66.2, U2.7(UD+)
LED_A: D5.2(A), R54.2
LED_CHG: D10.2(A), R97.2
LED_ST: R54.1, U9.23(IO21)
N2V5_REG: C79.2, D7.1(K), R76.1, TP14.1, U12.5(OUT)
NR_N: C78.1, U12.4(NR)
NR_P: C82.1, U6.4(NR)
OPTO_A: R100.2, U14.1(A)
P1N: D3.5(IO4), R21.1, R121.2
P1P: D4.1(IO1), R31.1, R131.2
P2N: D3.2(IO2), R22.1, R122.2
P2P: D3.4(IO3), R32.1, R132.2
P2V5_REG: C83.1, R79.1, TP15.1, U6.5(OUT)
P3N: D2.5(IO4), R23.1, R123.2
P3P: D3.1(IO1), R33.1, R133.2
P4N: D2.2(IO2), R24.1, R124.2
P4P: D2.4(IO3), R34.1, R134.2
P5N: D2.1(IO1), R25.1, R125.2
P6N: D1.5(IO4), R26.1, R126.2
P7N: D1.4(IO3), R27.1, R127.2
P8N: D1.2(IO2), R28.1, R128.2
PERM_B: Q2.1(B), R81.2, R82.1
PERM_C: Q2.3(C), R83.1
PERM_P: Q3.3(C), R85.1
PERM_PB: Q3.1(B), R83.2, R84.2
POS_EN: C85.1, R85.2, R86.1, U6.3(EN)
PWR_EN: Q4.3(C), R14.1, R91.2, U4.1(EN), U4.2(MODE), U14.4(C)
P_BIAS: D1.1(IO1), R40.2, R140.1
P_REF: D4.2(IO2), R39.1, R139.2
REF_BUF: R90.1, TP23.1, U13.1, U13.4(-)
REF_IN: C49.1, C89.2, R39.2, U13.3(+)
RXD0: J4.3(Pin_3), U9.36(RXD0)
SD_CLK: J3.5(CLK), R64.2
SD_CLK_R: R64.1, U9.32(IO39)
SD_CMD: J3.3(CMD), R58.2, U9.31(IO38)
SD_D0: J3.7(DAT0), R59.2, U9.33(IO40)
SD_D1: J3.8(DAT1), R60.2, U9.34(IO41)
SD_D2: J3.1(DAT2), R61.2, U9.35(IO42)
SD_D3: J3.2(DAT3/CD), R62.2, U9.24(IO47)
SD_DET: J3.10(DET_A), R63.2, U9.25(IO48)
SRB2: R90.2, U8.18(SRB2)
SW_CT: C72.1, U5.4(CT)
SW_ON: R91.1, SW1.2
SW_QOD: R72.2, U5.5(QOD)
TRIG_IN: J5.2(Pin_2), R53.1, U9.4(IO4)
TXD0: J4.2(Pin_2), U9.37(TXD0)
USB_DN: J1.A7(D-), J1.B7(D-), R65.1, U1.3(I/O2), U1.4(I/O2)
USB_DP: J1.A6(D+), J1.B6(D+), R66.1, U1.1(I/O1), U1.6(I/O1)
USB_PIN: R71.2, U2.12(PIN), U9.9(IO16)
VANA: C73.1, C86.1, D9.1(K), Q3.2(E), R10.1, R72.1, R73.1, R78.1, R84.1, TP10.1, U5.6(VOUT), U7.1(IN), U12.3(EN)
VBAT: C12.1, Q6.2(S), R102.1, U3.2(BAT), U3.3(BAT)
VBAT_SNS: C13.1, R10.2, R11.1, U9.39(IO1)
VBUS_CHG: F2.1, J7.A4(VBUS), J7.A9(VBUS), J7.B4(VBUS), J7.B9(VBUS), R100.1
VBUS_IN: F1.1, J1.A4(VBUS), J1.A9(VBUS), J1.B4(VBUS), J1.B9(VBUS)
VBUS_USB: C1.1, C2.1, C3.1, F1.2, U1.5(VBUS), U2.1(VBUS1)
VCAP1: C51.1, U8.28(VCAP1)
VCAP2: C52.1, U8.30(VCAP2)
VCAP3: C53.1, C54.1, U8.55(VCAP3)
VCAP4: C55.1, U8.26(VCAP4)
VCHG: C90.1, C91.1, C92.1, F2.2, PS1.1(+VIN)
VNEG: C76.2, R75.1, TP11.1, U11.2(OUT)
VNEG_F: C77.2, D7.2(A), R75.2, TP12.1, U12.2(IN)
VPOS_IN: C81.1, R78.2, TP13.1, U6.1(IN)
VREFP: C56.1, C57.1, U8.24(VREFP)
VSYS: C11.1, C14.1, C17.1, SW1.1, TP9.1, U3.10(OUT), U3.11(OUT), U4.10(VIN), U5.1(VIN)
V_ISO: C6.1, C7.1, C8.1, PS1.9(+VOUT), R92.1, R94.1, R97.1, U3.13(IN), U3.5(EN2)
~{ADS_CS}: R57.2, U8.39(~{CS})
~{ADS_DRDY}: R20.1, U8.47(~{DRDY})
~{ADS_PWDN}: U8.35(~{PWDN}), U10.5(2Y1)
~{ADS_RST}: U8.36(~{RESET}), U10.3(2Y0)
~{CHG}: D10.1(K), U3.9(~{CHG})
~{ESP_DRDY}: R20.2, U9.22(IO14)
~{ESP_PWDN}: R49.1, U9.11(IO18), U10.15(2A1)
~{ESP_RST}: R48.1, U9.12(IO8), U10.17(2A0)
~{PGOOD}: R8.1, U3.7(~{PGOOD}), U9.8(IO15)
```

Sin conectar a propósito: D1.6(NC), D1.7(NC), D1.9(NC), D1.10(NC), D2.6(NC), D2.7(NC), D2.9(NC), D2.10(NC), D3.6(NC), D3.7(NC), D3.9(NC), D3.10(NC), D4.4(IO3), D4.5(IO4), D4.6(NC), D4.7(NC), D4.9(NC), D4.10(NC), J1.A8(SBU1), J1.B8(SBU2), J4.1(Pin_1), J7.A6(D+), J7.B6(D+), J7.A7(D-), J7.B7(D-), J7.A8(SBU1), J7.B8(SBU2), U4.5(PG), U7.4(NC), U8.60(BIASREF), U8.27(NC), U8.29(NC), U8.64(RESERVED), U8.17(SRB1), U9.38(IO2), U9.15(IO3), U9.5(IO5), U9.6(IO6), U9.7(IO7), U9.28(IO35), U9.29(IO36), U9.30(IO37), U9.26(IO45), U9.16(IO46), U10.7(2Y2), U10.9(2Y3)
