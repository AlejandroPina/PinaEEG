import sys, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); t = d[:, 0]*1e3; b, p, e, u, d3, sy, va, iv, vp, u7, an, av, wi = (d[:, k] for k in range(1, 27, 2)); on = e > 1.2; dt = np.gradient(t)
    s = int((on[1:] & ~on[:-1]).sum()); q = t > 25; ae = an > 1.2; ca = int((~ae[1:] & ae[:-1]).sum()); m = q & ~on
    print(f"{f[:-4]:22s} encendidos {s}  {'ENCENDIDO' if on[-1] else 'apagado  '}  cortes de AN_ON {ca}  AVDD max {av.max():.2f}, >3,0 V {dt[av>3].sum():.2f} ms, final {av[-1]:.2f}  PWR_EN min tras 25 ms {e[q].min():.2f}  VSYS final {sy[-1]:.2f}")
