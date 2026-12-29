"""Tensiones, orden de encendido y rizado. PSRR del TPS723 (ficha: 48 dB a 10 kHz; ~40 dB a 100 kHz)."""
import sys, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); t = d[:, 0] * 1e3; neg, nin, vss, vdd, vsys, iv = (d[:, k] for k in range(1, 13, 2))
    k = lambda a, b: (t >= a) & (t < b); m = lambda x, a, b: np.trapezoid(x[k(a, b)], t[k(a, b)]) / (b - a)
    pp = lambda x, a, b: 1e3 * np.ptp(x[k(a, b)])
    print(f"{f[:-4]:10s} NEG {m(neg,6,8):.2f} NIN {m(nin,6,8):.2f} margen {m(vss,6,8)-nin[k(6,8)].max():.2f} V; AVSS {m(vss,6,8):.3f} AVDD {m(vdd,6,8):.3f} dif {m(vdd-vss,6,8):.3f}; "
          f"rizado NEG {pp(neg,7,8):.1f} NIN {pp(nin,7,8):.2f} mVpp -> AVSS ~{pp(nin,7,8)*10**(-40/20)*1e3:.0f} uVpp; salto 10 mA: AVSS {1e3*(vss[k(8,10)].max()-m(vss,7,8)):.0f} mV AVDD {1e3*(vdd[k(8,10)].min()-m(vdd,7,8)):.0f} mV")
    print(f"           AVSS max arranque {vss.max():.3f} V, AVDD max {vdd.max():.3f}, dif max {(vdd-vss).max():.3f}, Ientrada max {1e3*(-iv[k(.4,6)]).max():.0f} mA, consumo {-1e3*m(iv,6,8):.1f} mA, listo {t[np.argmax((vdd-vss)>4.75)]:.1f} ms")
