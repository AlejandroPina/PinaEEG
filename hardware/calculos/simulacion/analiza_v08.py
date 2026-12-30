"""Resumen de casos_v08.py. margen U12: AVSS - VNEG_F en su mínimo tras alcanzar AVSS -2,4 V, y en los 2 ms antes del evento."""
import sys, numpy as np
print("caso         AVSSmax  AVDDmin  AVDD-AVSSmax DVDDmax  AVDD-DVDD min/max | margen U12 arranque / regimen | U6 regimen | R78 W regimen  final AVSS/AVDD/DVDD   listo ms")
for f in sys.argv[1:]:
    d = np.loadtxt(f); t = d[:, 0] * 1e3; nin, vs, vd, dv, sy, pi, rn, rp, ib, va, en = (d[:, k] for k in range(1, 23, 2))
    ok = (vd - vs > 4.75) & (dv > 2.9); m = vs - nin; tl = t[np.argmax(ok)] if ok.any() else np.nan
    a = (vs < -2.4) & (t < 14); fin = t[-1]; r = (t > min(fin, 14.9 if fin > 26 else fin) - 2) & (t < min(fin, 14.9 if fin > 26 else fin))
    print(f"{f[:-4]:12s} {vs.max():+.3f} {vd.min():+7.2f} {(vd-vs).max():9.2f} {dv.max():10.2f}   {(vd-dv).min():6.2f}/{(vd-dv).max():.2f}      | {m[a].min() if a.any() else np.nan:8.3f} / {m[r].min():.3f}            | {(pi-vd)[r].min():6.2f}     | {((va-pi)**2/10)[t>fin-2].mean():6.3f}       {vs[-1]:.2f}/{vd[-1]:.2f}/{dv[-1]:.2f}   {tl:.1f}")
