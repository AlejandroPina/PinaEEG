"""Uso: analiza_bateria.py *.txt. Limites: BAT del BQ24074 no menor de -0,3 V; AO3401A, 30 V."""
import sys
import numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); t, v, b, i, p = d[:, 0], d[:, 1], d[:, 3], d[:, 5], d[:, 7]
    q = t > 5e-3
    print(f"{f[:-4]:26s} VBAT min {v.min():+.3f} final {v[-1]:+.3f} V | bateria final {-i[q].mean()*1e3:+8.2f} mA, pico {abs(i).max():5.1f} A | Q6 cae {(b-v)[q].mean()*1e3:+8.1f} mV, disipa {abs(p[q].mean())*1e3:.1f} mW, energia del golpe {np.sum(abs(p[1:])*np.diff(t)*(t[1:]<1.2e-3))*1e6:.0f} uJ")
