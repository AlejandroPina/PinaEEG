"""Como analiza_v084.py, mas VNEG_F - AVSS maximo en todo el recorrido (D7 lo sujeta) y AVSS maximo."""
import sys, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); assert d.shape[1] == 22, f; t = d[:, 0]*1e3; nin, vs, vd, dv, sy, pi, ng, rp, ib, va, en = (d[:, k] for k in range(1, 23, 2)); r = (t > 12.5) & (t < 14.9); s = vd - vs; dt = np.gradient(t)
    print(f"{f[4:-4]:22s} NIN {nin.max():+.3f}  AVSS {vs.max():+.3f}  NIN-AVSS {(nin-vs).max():+.3f}  AVDD-AVSS {s.max():.2f} (>5,5: {dt[s>5.5].sum():.2f} ms)  margen {(vs-nin)[r].min():+.3f}  final AVSS {vs[-1]:+.2f} AVDD {vd[-1]:.2f} DVDD {dv[-1]:.2f}")
