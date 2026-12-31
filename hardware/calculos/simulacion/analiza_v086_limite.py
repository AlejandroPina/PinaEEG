"""Corrientes de R73 (entrada) y R75 (salida) y momento del corte en casos_v086_limite.py. tau de prueba: 2, 5, 10 y 20 ms sobre la misma corriente."""
import sys, re, numpy as np
from scipy.signal import lfilter
for f in sys.argv[1:]:
    d = np.loadtxt(f); assert d.shape[1] == 20, f; t = d[:, 0]; nin, vs, vd, sy, va, vi, ng, nq, fi, li = (d[:, k] for k in range(1, 20, 2)); u = np.arange(0, t[-1], 1e-6); c = open(f[:-3] + "cir", encoding="latin1").read(); rf = float(re.search(r"^RF NQ NIN (\S+)", c, re.M)[1])
    ii = np.interp(u, t, (va - vi)/4.7); io = np.interp(u, t, (nin - nq)/rf)
    if "externo" in f: ii = ii*(np.interp(u, t, li) < .5)   # tras abrir el rele, VANA - VINV ya no es corriente
    q = []; med = lambda y: np.convolve(y, np.ones(250)/250, "same")
    ta = re.search(r"VFA FA 0 PWL\(0 0 ([\d.e-]+)", c); ta = float(ta[1]) if ta else 0
    for T in (2e-3, 5e-3, 10e-3, 20e-3): q.append(lfilter([1e-6/T], [1, -(1 - 1e-6/T)], ii).max()*1e3)
    if "sano" in f and "_int" not in f and "_ext" not in f:
        w = (u > t[-1] - 6e-3) & (u < t[-1] - 1.5e-3); m = med(ii)
        print(f"{f[6:-4]:20s} regimen entrada {ii[w].mean()*1e3:5.1f} salida {io[w].mean()*1e3:5.1f} mA; pico (media de 0,25 ms) {m.max()*1e3:5.0f} mA, {(m > .04).sum()/1e3:.2f} ms por encima de 40; filtrado con 2/5/10/20 ms: " + " / ".join("%.1f" % z for z in q))
    else:
        k = np.argmax(li > .5); tc = t[k] if li.max() > .5 else None; mi, mo = med(ii), med(io); s = (t > max(ta, 1e-3))
        print(f"{f[6:-4]:30s} {'NO corta' if tc is None else 'corta a los %6.2f ms de la averia' % ((tc - ta)*1e3)}; entrada max {mi.max()*1e3:4.0f}, salida max {mo.max()*1e3:4.0f} mA; >50 mA de salida {(mo > .05).sum()/1e3:5.2f} ms; al final entrada {ii[-3000:].mean()*1e3:5.1f}, salida {io[-3000:].mean()*1e3:5.1f}; VNEG_F max {nin.max():+.3f}, AVSS max {vs[s].max():+.3f}, AVDD-AVSS max {(vd-vs).max():.2f}, final AVDD {vd[-1]:+.2f} AVSS {vs[-1]:+.2f}")
