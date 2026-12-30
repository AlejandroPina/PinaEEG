# Diferencias de conexiones entre v0.8 y v0.81

Generado con `herramientas/diferencias_redes.py` a partir de las dos netlists.

## Piezas nuevas

- C99 (10n): 1=PW_CT, 2=GND
- C100 (100n): 1=VBAT, 2=GND
- C103 (100u 6.3V): 1=VCAP1, 2=-2V5A
- C104 (100n): 1=P25_SNS, 2=GND
- C105 (100n): 1=N25_SNS, 2=GND
- C106 (100n): 1=DVDD_SNS, 2=GND
- D15 (1N4148W): 1=OVT, 2=OVP_TEST
- D16 (BAT54W): 1=N25_SNS, 2=GND
- R141 (100k): 1=KB, 2=GND
- R142 (75k 0.1%): 1=+3V3, 2=OV3
- R143 (10k 0.1%): 1=OV3, 2=GND
- R144 (100k): 1=OV3, 2=GND
- R145 (100k): 1=OVT, 2=OVP
- R146 (47k): 1=VANA, 2=NEG_EN
- R147 (4.7 1W): 1=VANA, 2=DIG_IN
- R148 (75k 0.1%): 1=N25_M, 2=-2V5A
- R149 (470k 1%): 1=VBAT_M, 2=VBAT_SNS
- R151 (49.9k 0.1%): 1=M1N, 2=P1N
- R152 (49.9k 0.1%): 1=M2N, 2=P2N
- R153 (49.9k 0.1%): 1=M3N, 2=P3N
- R154 (49.9k 0.1%): 1=M4N, 2=P4N
- R155 (49.9k 0.1%): 1=M5N, 2=P5N
- R156 (49.9k 0.1%): 1=M6N, 2=P6N
- R157 (49.9k 0.1%): 1=M7N, 2=P7N
- R158 (49.9k 0.1%): 1=M8N, 2=P8N
- R161 (49.9k 0.1%): 1=M1P, 2=P1P
- R162 (49.9k 0.1%): 1=M2P, 2=P2P
- R163 (49.9k 0.1%): 1=M3P, 2=P3P
- R164 (49.9k 0.1%): 1=M4P, 2=P4P
- R169 (49.9k 0.1%): 1=M_REF, 2=P_REF
- R170 (49.9k 0.1%): 1=P_BIAS, 2=M_BIAS
- SW4 (ARRANQUE): 1=VBAT, 2=KB
- TP27 (VPWR): 1=VPWR
- U16 (TPS3700DDC): 1=(sin conectar), 2=GND, 3=GND, 4=OV3, 5=VBAT, 6=PWR_EN
- U17 (TPS22810DBV): 1=VBAT, 2=GND, 3=PWR_EN, 4=PW_CT, 5=VPWR, 6=VPWR

## Piezas retiradas

Ninguna.

## Valores cambiados

- C86: 1u -> 10u
- C96: 10n -> 1n
- C97: 100n -> 22n
- Q6: AO3407A -> AO4407A
- R10: 1M 1% -> 470k 1%
- R14: 25.5k 1% -> 26.1k 1%
- R21: 75k 0.1% -> 49.9k 0.1%
- R22: 75k 0.1% -> 49.9k 0.1%
- R23: 75k 0.1% -> 49.9k 0.1%
- R24: 75k 0.1% -> 49.9k 0.1%
- R25: 75k 0.1% -> 49.9k 0.1%
- R26: 75k 0.1% -> 49.9k 0.1%
- R27: 75k 0.1% -> 49.9k 0.1%
- R28: 75k 0.1% -> 49.9k 0.1%
- R31: 75k 0.1% -> 49.9k 0.1%
- R32: 75k 0.1% -> 49.9k 0.1%
- R33: 75k 0.1% -> 49.9k 0.1%
- R34: 75k 0.1% -> 49.9k 0.1%
- R39: 75k 0.1% -> 49.9k 0.1%
- R40: 75k 0.1% -> 49.9k 0.1%
- R73: 4.7 -> 4.7 1W
- R75: 4.7 -> 4.7 1W
- R118: 150k -> 75k 0.1%
- R121: 75k 0.1% -> 51k 0.1%
- R122: 75k 0.1% -> 51k 0.1%
- R123: 75k 0.1% -> 51k 0.1%
- R124: 75k 0.1% -> 51k 0.1%
- R125: 75k 0.1% -> 51k 0.1%
- R126: 75k 0.1% -> 51k 0.1%
- R127: 75k 0.1% -> 51k 0.1%
- R128: 75k 0.1% -> 51k 0.1%
- R131: 75k 0.1% -> 51k 0.1%
- R132: 75k 0.1% -> 51k 0.1%
- R133: 75k 0.1% -> 51k 0.1%
- R134: 75k 0.1% -> 51k 0.1%
- R139: 75k 0.1% -> 51k 0.1%
- R140: 75k 0.1% -> 51k 0.1%

## Patillas que cambian de red

- C8.1: VBAT -> VPWR
- C86.1: VANA -> DIG_IN
- C93.1: VBAT -> VPWR
- C97.1: VBAT -> KB
- D9.1: VANA -> DIG_IN
- D10.1: VBAT -> VPWR
- Q6.1: BAT_G -> BAT_P
- Q6.3: BAT_F -> BAT_P
- Q6.4: - -> BAT_G
- Q6.5: - -> BAT_F
- Q6.6: - -> BAT_F
- Q6.7: - -> BAT_F
- Q6.8: - -> BAT_F
- R10.2: VBAT_SNS -> VBAT_M
- R118.2: -2V5A -> N25_M
- R121.2: P1N -> M1N
- R122.2: P2N -> M2N
- R123.2: P3N -> M3N
- R124.2: P4N -> M4N
- R125.2: P5N -> M5N
- R126.2: P6N -> M6N
- R127.2: P7N -> M7N
- R128.2: P8N -> M8N
- R131.2: P1P -> M1P
- R132.2: P2P -> M2P
- R133.2: P3P -> M3P
- R134.2: P4P -> M4P
- R139.2: P_REF -> M_REF
- R140.1: P_BIAS -> M_BIAS
- U4.2: PWR_EN -> (sin conectar)
- U4.3: VBAT -> VPWR
- U7.1: VANA -> DIG_IN
- U9.38: (sin conectar) -> OVP_TEST
- U12.3: VANA -> NEG_EN
- U14.1: VBAT -> VPWR
- U14.3: PWR_EN -> VPWR
