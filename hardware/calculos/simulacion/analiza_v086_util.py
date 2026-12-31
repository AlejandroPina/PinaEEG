"""Resultado de casos_v086_util.py: maximos y regimen (ultimo ms)."""
import sys, re, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); assert d.shape[1] == 14 and d[-1, 0] > .0299, f; t = d[:, 0]; va, vi, xa, ng, nq, nin, vs = (d[:, k] for k in range(1, 14, 2)); c = open(f[:-3] + "cir", encoding="latin1").read()
    rx = float(re.search(r"^RX XA NEG (\S+)", c, re.M)[1]); ix = (xa - ng)/rx; w = t > .029; i = ix[w].mean(); r = (t > 4.9e-3)
    e = np.trapezoid(ix[r]**2*rx, t[r])*1e3 - ix[w].mean()**2*rx*(t[-1] - 5e-3)*1e3
    print(f"{f[4:-4]:20s} INV_IN {vi[w].mean():.2f}  VNEG max {ng.max():+.2f} fin {ng[-1]:+.2f}  VNEG_F max {nin.max():+.3f} fin {nin[-1]:+.3f}  AVSS {vs.max():+.3f}  IX pico {abs(ix).max():5.2f} A regimen {i*1e3:4.0f} mA  RX {i*i*rx:.2f} W  R73 {((va-vi)[w]**2).mean()/4.7:.2f} W  D20 {ng[w].mean()*i:.2f} W")
