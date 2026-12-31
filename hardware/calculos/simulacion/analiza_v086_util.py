"""Resultado de casos_v086_util.py: maximos, regimen (ultimo 0,5 ms), I2t y energia de RX en los primeros 100 us y, si VNEG_F pasa de +0,25 V, cuanto tarda en llegar a +0,30."""
import sys, re, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); c = open(f[:-3] + "cir", encoding="latin1").read(); fin = float(re.search(r"^\.tran \S+ (\S+)", c, re.M)[1]); assert d.shape[1] == 14 and d[-1, 0] > fin*.999, f; t = d[:, 0]; va, vi, xb, ng, nq, nin, vs = (d[:, k] for k in range(1, 14, 2))
    rx = float(re.search(r"^RX XB NEG (\S+)", c, re.M)[1]); ix = (xb - ng)/rx; w = t > fin - .5e-3; t0 = t[np.argmax(abs(ix) > .1)] if rx >= 1 else 0; r = (t >= t0) & (t < t0 + 1e-4); E = np.trapezoid(ix[r]**2*rx, t[r])*1e3
    # corriente en regimen: por R73, que no depende de la resta de nudos casi iguales
    i = ((va - vi)[w]/4.7).mean(); s = f"{f[4:-4]:26s} R73 {i*1e3:4.0f} mA {i*i*4.7:.2f} W  RX {i*i*rx:.2f} W  VNEG max {ng.max():+.2f} fin {ng[-1]:+.3f}  VNEG_F max {nin.max():+.3f} fin {nin[-1]:+.3f}  AVSS max {vs.max():+.3f} fin {vs[-1]:+.2f}  INV_IN fin {vi[-1]:.2f} VANA fin {va[-1]:.2f}"
    if rx >= 1: s += f"  IX pico {abs(ix).max():.2f} A, I2t {np.trapezoid(ix[r]**2, t[r])*1e6:.0f} uA2s, E {E:.3f} mJ"
    if "F_X_rx0" in f: s += f"  IX pico {abs(ix).max():.0f} A"
    if nin.max() > .30: v = nin*(t > (0 if "previo" in f or "sinU12_0C" in f else 5.0e-3)); a, b = (t[np.argmax(v > z)] for z in (.25, .30)); s += f"  de 0,25 a 0,30 V en {(b-a)*1e6:.1f} us"
    print(s)
