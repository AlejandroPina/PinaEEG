"""Margen de fase del lazo BIAS de PinaEEG (modelo lineal, sin medir).

Lazo: cuerpo -> electrodos -> suma de las salidas P y N de los PGA -> amplificador BIAS
(GBW 100 kHz típ.) con R41 || C50 -> R40 -> electrodo BIAS -> cuerpo.
El cuerpo carga con su capacidad y con los cables de los otros 11 electrodos montados.
La hoja de datos del ADS1299 da dos valores para la resistencia de suma: 220 k (figuras) y 330 k (ecuación 11).
Exige sumar P y N en cada canal participante. Las capacidades y el GBW se barren: no hay máximos publicados.
"""
from itertools import product

import numpy as np

f = np.logspace(-1, 6, 2500)
s = 2j * np.pi * f


def par(a, b):
    return a * b / (a + b)


def margen(ze, cc, cu, gbw, n, ri, cf, rb=120e3, rs=62e3, ne=11):
    a = 2 * np.pi * gbw / (s + 2 * np.pi * gbw / 1e5)
    zf, zi = par(1e6, 1 / (s * cf)), ri / (2 * n)
    beta = zi / (zi + zf)
    inv = (1 - beta) * a / (1 + a * beta)
    yb = s * cu + ne / (ze + 1 / (s * cc + 1 / (rs + 1 / (s * 20e-12))))
    zb = 1 / (s * cc + 1 / (ze + 1 / yb))
    v = zb / (rb + zb) * (1 / yb) / (ze + 1 / yb)
    lazo = inv * v / (1 + s * cc * ze) * (1 / (1 + s * rs * 160e-12) + 1 / (1 + s * rs * 20e-12)) / 2 / (1 + s / (2 * np.pi * 60e3))
    m, fase = abs(lazo), np.unwrap(np.angle(lazo))
    c = np.where((m[:-1] >= 1) & (m[1:] < 1))[0]
    return 180 + np.degrees(fase[c]).min() if len(c) else 180.0


GBW = (50e3, 100e3, 200e3)
USO = list(product((2e3, 10e3, 50e3), (50e-12, 150e-12, 300e-12), (50e-12, 200e-12, 500e-12), GBW))
EXTREMO = list(product((200e3,), (300e-12, 1e-9), (200e-12, 1e-9), GBW))
if __name__ == "__main__":
    print("Peor margen (grados): uso previsto / extremo, y ayuda de BIAS a 50 Hz")
    for cf in (1.5e-9, 10e-9, 22e-9, 33e-9, 47e-9):
        fila = []
        for ri, n in product((330e3, 220e3), (4, 8)):
            u, e = (min(margen(z, c, cu, g, n, ri, cf) for z, c, cu, g in q) for q in (USO, EXTREMO))
            fila.append(f"{ri/1e3:.0f}k, {n} canales: {u:3.0f}/{e:3.0f}, {20*np.log10(1 + abs(par(1e6, 1/(2j*np.pi*50*cf)))*2*n/ri):2.0f} dB")
        print(f"C50 {cf*1e9:4.1f} nF | " + " | ".join(fila))
