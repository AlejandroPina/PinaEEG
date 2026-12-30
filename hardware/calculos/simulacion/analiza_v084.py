"""NIN = VNEG_F (maximo admitido +0,3 V); AVSS (+0,2); margen de U12 = AVSS - VNEG_F en regimen, antes de la averia; R175 en W: pico y al final."""
import sys, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); t = d[:, 0]*1e3; nin, vs, vd, dv, sy, pi, ng, rp, ib, va, en = (d[:, k] for k in range(1, 23, 2)); r = (t > 12.5) & (t < 14.9); p = (vd-dv)**2/10; s = vd - vs; dt = np.gradient(t)
    print(f"{f[4:-4]:22s} NIN max {nin.max():+.3f}  AVSS max {vs.max():+.3f}  AVDD-AVSS max {s.max():.2f} (>5,5: {dt[s>5.5].sum():.2f} ms)  DVDD max {dv.max():.2f}, regimen {dv[r].min():.3f}  margen U12 {(vs-nin)[r].min():+.3f}  VNEG max {ng.max():+.2f}  R175 {p.max():.2f}/{p[t>t[-1]-1].mean():.3f}  final AVSS {vs[-1]:+.2f} AVDD {vd[-1]:.2f} DVDD {dv[-1]:.2f} VANA {va[-1]:.2f}")
