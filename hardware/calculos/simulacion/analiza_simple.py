"""Limites del ADS1299: AVDD-AVSS 5,5 V; AVSS de -3 a +0,2 V; DVDD 3,9 V. TPS7A20: EN y salida, hasta su entrada (VANA) + 0,3 V."""
import sys,numpy as np
print("caso            AVSS min/max   AVDD min/max  DVDD max  AVDD-AVSS  AVDD-DVDD       margen     EN-VANA  DVDD-VANA  Ient  final            listo")
for f in sys.argv[1:]:
    d=np.loadtxt(f); t=d[:,0]*1e3; nin,vs,vd,dv,sy,pi,rn,rp,ib,va,en=(d[:,k] for k in range(1,23,2))
    q=(t>11)&(t<14.9); ok=(vd-vs>4.75)&(dv>2.9)
    print(f"{f[:-4]:15s} {vs.min():5.2f}/{vs.max():+.3f}  {vd.min():+.2f}/{vd.max():.2f} {dv.max():6.2f} {(vd-vs).max():9.2f}    {(vd-dv).min():.2f}/{(vd-dv).max():.2f}   {(vs-nin)[q].min():.2f}/{(pi-vd)[q].min():.2f}  {(en-va).max():+.2f}   {(dv-va).max():+.2f}  {(-ib[t>.4]).max()*1e3:5.0f}  {vs[-1]:.2f}/{vd[-1]:.2f}/{dv[-1]:.2f}  {t[np.argmax(ok)] if ok.any() else float('nan'):.1f}")
