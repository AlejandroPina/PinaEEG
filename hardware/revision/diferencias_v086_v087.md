# Diferencias de conexiones entre v0.86 y v0.87

Generado con `herramientas/diferencias_redes.py`.

## Piezas nuevas

- C109 (470n): 1=IMON_F, 2=GND
- C110 (100n): 1=+3V3, 2=GND
- C111 (100n): 1=VBAT, 2=GND
- D23 (1N4148W): 1=ILIM_N, 2=AN_ON
- D24 (1N4148W): 1=ILIM_N, 2=PWR_EN
- R177 (1 2W): 1=VANA, 2=INV_S
- R178 (0): 1=D21_K, 2=GND
- R179 (64.9k 1%): 1=+3V3, 2=V33_M
- R180 (10k): 1=V33_M, 2=GND
- R181 (66.5k 1%): 1=IMON, 2=IMON_F
- R182 (66.5k 1%): 1=IMON_F, 2=GND
- TP28 (D21_K): 1=D21_K
- TP29 (INV_S): 1=INV_S
- TP30 (IMON_F): 1=IMON_F
- TP31 (ILIM_N): 1=ILIM_N
- U19 (INA180A1DBV): 1=IMON, 2=GND, 3=VANA, 4=INV_S, 5=+3V3
- U20 (TPS3700DDC): 1=AN_ON, 2=GND, 3=V33_M, 4=IMON_F, 5=VBAT, 6=ILIM_N

## Piezas retiradas

Ninguna.

## Valores cambiados

- R73: 4.7 2W -> 3.9 2W

## Patillas que cambian de red

- D21.1: GND -> D21_K
- R73.1: VANA -> INV_S
