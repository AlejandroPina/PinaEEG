"""Compara opciones de resistencia serie en los electrodos de PinaEEG.

Hipótesis: AVDD 5,25 V (máximo del ADS1299), resistencias al -1 %, cuerpo de 0 ohmios,
300 K, ADC con 0,14 uVrms en 65,5 Hz, 20 pF por entrada (típico, sin tolerancia publicada)
y 8 entradas colgando de SRB2 en modo monopolar.
"""
from math import log10, pi, sqrt

V, K4T, CIN = 5.25, 4 * 1.380649e-23 * 300, 20e-12
ADC = 0.14e-6 / sqrt(65.5)


def par(r1, r2=0.0):
    return V / (0.99 * (r1 + r2)) * 1e6


def ruido(r, bw):
    """Electrodo activo + referencia + ADC, uVrms."""
    return sqrt((K4T * 2 * r + ADC ** 2) * bw) * 1e6


def cmrr(r, dc):
    """Rechazo de 50 Hz limitado por la diferencia de capacidad a masa, dB, sin contar BIAS."""
    return -20 * log10(2 * pi * 50 * r * dc)


print("nombre        F1 pin   F2 ESD   F3 chip  (uA) | ruido 65 Hz  100 Hz (uVrms) | CMRR sin/con equilibrar (dB)")
for n, re, rb in (("Actual", 4990, 10e3), ("A BIAS", 4990, 107e3), ("B Repartida", 53.6e3, 107e3),
                  ("C 100k", 100e3, 107e3), ("D 267k", 267e3, 536e3)):
    f1 = par(re, rb)               # un pin del ADC a 5 V, retorno por BIAS
    f2 = par(rb)                   # protector ESD en corto a masa, BIAS saturado a 5 V
    f3 = max(par(re, re), f1)      # chip averiado: un electrodo a 5 V y otro a 0 V
    print(f"{n:12s} {f1:7.0f} {f2:8.0f} {f3:8.0f}        | {ruido(re, 65.5):8.2f} {ruido(re, 100):8.2f}          |"
          f" {cmrr(re, 7 * CIN):5.0f} {cmrr(re, 30e-12):5.0f}")
for r, c in ((4990, 1e-9), (53.6e3, 1e-9), (53.6e3, 47e-12)):
    print(f"R={r:.0f} C={c*1e12:.0f}p: a masa con 6 % de desajuste CMRR {cmrr(r, 0.06*c):.0f} dB; "
          f"diferencial, corte {1/(2*pi*2*r*c)/1e3:.0f} kHz, diafonia a 100 Hz {2*pi*100*r*c*100:.2f} %")

print("\nAvería del ADC que afecta a varias patillas a la vez (11 electrodos montados y BIAS a 120k), uA")
for re in (62e3, 100e3):
    grupo = lambda a, z: V / (0.99 * (re / a + 1 / (z / re + 1 / 120e3))) * 1e6
    print(f"R={re/1e3:.0f}k: uno a 5 V y los demas a 0 V {grupo(1, 10):.0f}; REF contra 8 canales {V/(0.99*(re+re/8))*1e6:.0f}; total por el cuerpo, 6 contra 5 y BIAS {grupo(6, 5):.0f}")
