"""Margen de fase del lazo BIAS de PinaEEG (modelo lineal, sin medir).

Lazo: cuerpo -> R de electrodo -> 8 canales -> suma con 330 k por salida de PGA -> amplificador
BIAS (GBW 100 kHz típ.) con R41 || C50 -> R40 -> electrodo BIAS -> cuerpo.
Suposiciones: un polo en el amplificador, ganancia de modo común de los PGA = 1 y un polo de PGA,
capacidad de cables y cuerpo concentrada. GBW y capacidades se barren porque no hay máximos publicados.
"""
from itertools import product

import numpy as np

f = np.logspace(-1, 6.5, 6000)
s = 2j * np.pi * f


def par(a, b):
    return a * b / (a + b)


def margen(rb, re, ze, ccab, ccuerpo, gbw, nch, fpga=60e3, rf=1e6, cf=1.5e-9):
    a = 2 * np.pi * gbw / (s + 2 * np.pi * gbw / 1e5)                 # lazo abierto, 100 dB en continua
    zf, zi = par(rf, 1 / (s * cf)), 330e3 / (2 * nch)
    beta = zi / (zi + zf)
    inv = (1 - beta) * a / (1 + a * beta)                             # módulo de la etapa inversora
    ycab, ycu = s * ccab, s * ccuerpo
    # R40 -> nodo con cable -> electrodo BIAS -> cuerpo cargado
    y2 = ycu + 1 / 1e12
    z_b = 1 / (ycab + 1 / (ze + 1 / y2))
    v_cuerpo = z_b / (rb + z_b) * (1 / y2) / (ze + 1 / y2)
    ref = 1 / (1 + s * ccab * ze) / (1 + s * re * 160e-12)            # REF alimenta 8 entradas de 20 pF
    act = 1 / (1 + s * ccab * ze) / (1 + s * re * 20e-12)
    lazo = inv * v_cuerpo * (ref + act) / 2 / (1 + s / (2 * np.pi * fpga))
    m, fase = np.abs(lazo), np.unwrap(np.angle(lazo))
    cr = np.where((m[:-1] >= 1) & (m[1:] < 1))[0]
    return (180 + np.degrees(fase[cr]).min(), f[cr[-1]]) if len(cr) else (180.0, 0.0)


if __name__ == "__main__":
    print("Peor margen de fase en el barrido (electrodo 1 k a 200 k, cable 20 p a 1 n, cuerpo 50 p a 5 n, GBW 50 a 200 kHz, 1 a 8 canales)")
    for n, rb, re in (("A 107k/4,99k", 107e3, 4990), ("B 120k/53,6k", 120e3, 53.6e3), ("B 120k/59k", 120e3, 59e3), ("B 120k/62k", 120e3, 62e3)):
        for cf in (1.5e-9, 4.7e-9, 10e-9):
            r = [(margen(rb, re, z, cc, cu, g, k, cf=cf), z, cc, cu, g, k) for z, cc, cu, g, k in
                 product((1e3, 10e3, 50e3, 200e3), (20e-12, 200e-12, 1e-9), (50e-12, 300e-12, 1e-9, 5e-9), (50e3, 100e3, 200e3), (1, 2, 8))]
            t = min(r, key=lambda x: x[0][0])
            v = sum(x[0][0] < 45 for x in r)
            print(f"{n:14s} Cf {cf*1e9:4.1f} nF: peor {t[0][0]:6.1f} grados a {t[0][1]:7.0f} Hz | bajo 45: {v}/{len(r)} | Ze={t[1]:.0f} Ccab={t[2]*1e12:.0f}p Ccuerpo={t[3]*1e12:.0f}p GBW={t[4]/1e3:.0f}k n={t[5]}")

    print("\nUso previsto (electrodo 2 k a 50 k, cable 50 a 300 p, cuerpo 50 a 500 p, GBW 50 a 200 kHz) y ayuda a 50 Hz")
    for rb, re in ((107e3, 4990), (120e3, 59e3)):
        for rf, cf in ((1e6, 1.5e-9), (1e6, 4.7e-9), (1e6, 10e-9), (1e6, 22e-9), (1e6, 47e-9)):
            fila = []
            for k in (1, 2, 4, 8):
                p = min(margen(rb, re, z, cc, cu, g, k, rf=rf, cf=cf)[0] for z, cc, cu, g in
                        product((2e3, 10e3, 50e3), (50e-12, 150e-12, 300e-12), (50e-12, 200e-12, 500e-12), (50e3, 100e3, 200e3)))
                zf = abs(par(rf, 1 / (2j * np.pi * 50 * cf)))
                fila.append(f"n={k}: {p:5.0f} gr, {20*np.log10(1 + zf * 2 * k / 330e3):4.1f} dB")
            print(f"R40 {rb/1e3:.0f}k Rs {re/1e3:4.1f}k Cf {cf*1e9:4.1f}n | " + " | ".join(fila))
