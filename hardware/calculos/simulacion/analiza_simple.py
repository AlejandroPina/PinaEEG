"""Limites del ADS1299: AVDD-AVSS 5,5 V; AVSS de -3 a +0,2 V; DVDD 3,9 V. Recomendado AVDD-DVDD de -2,1 a 3,6 V."""
import sys, numpy as np
print(f"{'caso':18s} AVSS min/max    AVDD max  DVDD max  AVDD-AVSS  AVDD-DVDD min/max  mayor-AVSS  margen -/+  inversa mA -/+  Ient mA  al final AVSS/AVDD/DVDD  listo ms")
for f in sys.argv[1:]:
    d = np.loadtxt(f); t = d[:, 0]*1e3; nin, vs, vd, dv, sy, pi, rn, rp, ib = (d[:, k] for k in range(1, 19, 2))
    q = (t > 11) & (t < 14.9); ok = (vd - vs > 4.75) & (dv > 2.9)
    print(f"{f[:-4]:18s} {vs.min():5.2f}/{vs.max():+.3f}  {vd.max():8.2f} {dv.max():9.2f} {(vd-vs).max():10.2f} {(vd-dv).min():9.2f}/{(vd-dv).max():.2f} {(np.maximum(vd,dv)-vs).max():14.2f}"
          f"   {(vs-nin)[q].min():.2f}/{(pi-vd)[q].min():.2f}   {rn.max()*1e3:6.1f}/{rp.max()*1e3:.1f} {(-ib[t>.4]).max()*1e3:9.0f}   {vs[-1]:.2f}/{vd[-1]:.2f}/{dv[-1]:.2f}   {t[np.argmax(ok)] if ok.any() else float('nan'):.1f}")
