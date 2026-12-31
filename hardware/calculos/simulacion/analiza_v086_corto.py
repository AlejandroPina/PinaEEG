"""Ultimos 10 ms de casos_v086_corto.py. Potencia de U11 = la de sus cuatro interruptores. Tj con 210 C/W y 50 C de ambiente."""
import sys, re, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); assert d.shape[1] == 24 and d[-1, 0] > .0449, f; t = d[:, 0]; nin, vs, vd, sy, va, vi, ng, nq, cp, cm, pa, qa = (d[:, k] for k in range(1, 24, 2))
    m = re.search(r"model SW SW\(Ron=([\d.]+)", open(f[:-3] + "cir", encoding="latin1").read()); ron = float(m[1]); w = t > .035; T = t[w][-1] - t[w][0]
    av = lambda y: np.trapezoid(y[w], t[w])/T
    p = (((vi - cp)**2 + cm**2)*(pa > .5) + (cp**2 + (cm - ng)**2)*(qa > .5))/ron; io = (nin - nq)/4.7; pu = av(p); iin = av((va - vi)/4.7)
    print(f"{f[6:-4]:22s} VNEG {av(ng):+.2f}  salida {av(io)*1e3:4.0f} mA (eficaz {av(io**2)**.5*1e3:.0f})  entrada {iin*1e3:4.0f} mA  U11 {pu:.2f} W, Tj {50+210*pu:.0f} C  R73 {av((va-vi)**2)/4.7:.2f} W  R75 {av(io**2)*4.7:.2f} W  Q9 {av((nq-ng)*io)*1e3:4.0f} mW  VNEG_F max {nin.max():+.3f}  AVSS {vs[-1]:+.2f}  AVDD {vd[-1]:+.2f}  VSYS {av(sy):.2f}")
