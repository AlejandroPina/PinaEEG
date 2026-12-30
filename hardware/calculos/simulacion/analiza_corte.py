"""Encendidos y apagados de PWR_EN en cada caso de casos_corte.py."""
import sys, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); t = d[:, 0] * 1e3; vb, pe, uv = d[:, 1], d[:, 3], d[:, 5]; on = pe > 1.2
    ch = np.flatnonzero(np.diff(on.astype(int)))
    print(f"{f[:-4]:12s} UV max {uv.max():.2f}  PWR_EN max {pe.max():.2f}  final {'ON ' if on[-1] else 'OFF'} UV {uv[-1]:.3f} VBAT {vb[-1]:.2f} ", " ".join(f"{t[i]:.1f}ms:{'ON' if on[i+1] else 'OFF'}@{vb[i]:.2f}V" for i in ch[:10]))
