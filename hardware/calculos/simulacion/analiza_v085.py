"""NIN = VNEG_F (maximo admitido +0,3 V por U12). R73: potencia al final. Columnas: NIN AVSS AVDD DVDD VSYS VPI NEG iVRP iVB VANA VINV."""
import sys, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); assert d.shape[1] == 22, f; t = d[:, 0]*1e3; nin, vs, vd, dv, sy, pi, ng, rp, ib, va, iv = (d[:, k] for k in range(1, 23, 2)); u = t > t[-1] - 3; r = (t > 12.5) & (t < 14.9)
    p = (va - iv)**2/4.7
    print(f"{f[7:-4]:20s} fin {t[-1]:.0f} ms  NIN max {nin.max():+.4f} final {nin[-1]:+.4f}  AVSS max {vs.max():+.3f}  AVDD-AVSS max {(vd-vs).max():.2f}  margen U12 {(vs-nin)[r].min():+.3f}  VNEG max {ng.max():+.2f}  R73 {p[u].mean():.2f} W  VSYS {sy[-1]:.2f}  VANA {va[-1]:.2f}")
