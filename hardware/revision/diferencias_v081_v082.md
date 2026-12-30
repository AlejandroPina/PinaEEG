# Diferencias de conexiones entre v0.81 y v0.82

Generado con `herramientas/diferencias_redes.py` a partir de las dos netlists.

## Piezas nuevas

- C107 (100n): 1=VSYS, 2=GND
- D17 (BAT54W): 1=NWIN, 2=GND
- D18 (1N4148W): 1=WINB, 2=AN_ON
- D19 (1N4148W): 1=WINB, 2=PWR_EN
- R150 (100k): 1=NEG_EN, 2=GND
- R171 (57.6k 0.1%): 1=+2V5A, 2=PWIN
- R172 (10k 0.1%): 1=PWIN, 2=GND
- R173 (80.6k 0.1%): 1=VSYS, 2=NWIN
- R174 (75k 0.1%): 1=NWIN, 2=-2V5A
- U18 (TPS3700DDC): 1=AN_ON, 2=GND, 3=NWIN, 4=PWIN, 5=VSYS, 6=WINB

## Piezas retiradas

Ninguna.

## Valores cambiados

- C74: 10u -> 22u
- C86: 10u -> 22u
- C97: 22n -> 10n

## Patillas que cambian de red

