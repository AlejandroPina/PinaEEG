"""Resumen de casos_v081.py. Limites absolutos: INV_IN 5,8 (LM2664), VPOS_IN 6,0 (TPS732), U7_IN 6,5 (TPS7A20), VANA/EN de U12 5,5 (TPS723), +3V3 3,6 (ESP32-S3)."""
import sys, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); t = d[:, 0]*1e3; b, p, e, u, d3, sy, va, iv, vp, u7, an = (d[:, k] for k in range(1, 23, 2))
    on = e > 1.2; sube = int((on[1:] & ~on[:-1]).sum()); baja = int((~on[1:] & on[:-1]).sum()); dt = np.gradient(t)
    if f[0] in "AB": print(f"{f[:-4]:24s} encendidos {sube} cortes {baja}  UVmax {u.max():.2f}  final {'ENCENDIDO' if on[-1] else 'apagado  '} VBAT {b[-1]:.2f} 3V3 {d3[-1]:.2f}")
    elif f[0] == "C": print(f"{f[:-4]:24s} VSYS {sy.max():.2f}  VANA {va.max():.2f} (>5,5: {dt[va>5.5].sum()*1e3:.0f} us)  INV_IN {iv.max():.2f}  VPOS_IN {vp.max():.2f}  U7_IN {u7.max():.2f}  final VANA {va[-1]:.2f}")
    else: print(f"{f[:-4]:24s} 3V3 max {d3.max():.2f} V; >3,6: {dt[d3>3.6].sum():.3f} ms; >3,9: {dt[d3>3.9].sum():.3f} ms; final 3V3 {d3[-1]:.2f}  cortes {baja} encendidos {sube}  {'ENCENDIDO' if on[-1] else 'apagado'}")
