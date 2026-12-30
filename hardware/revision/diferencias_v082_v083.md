# Diferencias de conexiones entre v0.82 y v0.83

Generado con `herramientas/diferencias_redes.py` a partir de las dos netlists.

## Piezas nuevas

- C108 (1n): 1=PWIN, 2=GND
- D20 (SS34): 1=GND, 2=VNEG
- D21 (B5819W): 1=GND, 2=VNEG_F
- R175 (10): 1=+2V5A, 2=ADS_DVDD

## Piezas retiradas

- C86 (22u)
- D9 (B5819W)
- R87 (10k)
- R88 (10k)
- R89 (2.2k 1%)
- R147 (4.7 1W)
- U7 (TPS7A2030PDBVR)

## Valores cambiados

- R19: 47 -> 220
- R20: 47 -> 220

## Patillas que cambian de red

