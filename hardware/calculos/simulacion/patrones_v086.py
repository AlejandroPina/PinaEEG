"""Que mide cada ensayo de TP12 con la pieza sana, abierta o en corto (B5, B8, B9), v0.86. Placa sin alimentar y descargada.
Desde TP12: R176 a masa, D21 a masa, D7 hacia TP16, U12 y R75 -> Q9 -> VNEG (D20). Con menos de 0,25 V, el diodo de Q9 (silicio) y su canal se desprecian: por comprobar.
Diodos: Vf de 0,28 a 0,45 V a 0,1 A; 15 a 35 C; R176 +-1 %; Q9+U12: 0 a 7 uA de incertidumbre. Uso: python patrones_v086.py
El paso 2 (D21) queda SUSTITUIDO por patrones_v086b.py: aqui TP16 se da por impuesto y D6 no entra."""
import itertools, numpy as np
from scipy.optimize import brentq
from fuga_v086 import isat, K, N
def e(vf, tc, v): return isat(vf, tc)*np.expm1(v/(N*K*(tc + 273.15)))*1e6
CASOS = list(itertools.product((.28, .32, .38, .45), (15, 25, 35), (2178, 2200, 2222), (-7, 0, 7)))
def rango(f): q = [f(*c) for c in CASOS]; return min(q), max(q)
def nudo(v, vs, r=True, d21=True, d7=True, rp=None):
    """Corriente que entrega la fuente de TP12, uA; vs = TP16; rp = corto parcial a masa"""
    return lambda vf, tc, r176, fu: (v/r176*1e6 if r else 0) + (e(vf, tc, v) if d21 else 0) + (e(vf, tc, v - vs) if d7 else 0) + (v/rp*1e6 if rp else 0) + fu
def forzada(vs, imax, vtope, **k):
    """Tension en TP12 al forzar imax uA con tope vtope; TP16 a vs"""
    def g(*c):
        h = lambda v: nudo(v, vs, **k)(*c) - imax
        return vtope if h(vtope) < 0 else brentq(h, -.01, vtope)
    return g
if __name__ == "__main__":
    f = lambda q: "%8.1f a %8.1f uA" % q
    AV = (("sano", {}), ("R176 abierta", dict(r=0)), ("D21 abierto", dict(d21=0)), ("fuga de 10 kohm", dict(rp=1e4)), ("fuga de 1 kohm", dict(rp=1e3)), ("corto parcial de 47 ohm", dict(rp=47)), ("corto de 1 ohm", dict(rp=1)))
    print("== B5 dentro de la placa, TP12 a +0,1 V y TP16 a 0 V. Hay que restar: R176 %.1f a %.1f uA; D21 mas D7" % (.1/2222e-6, .1/2178e-6), f(rango(lambda vf, tc, r, fu: 2*e(vf, tc, .1))))
    print("== B9 como estaba en la v0.86 (+0,05 V en TP12, TP16 a 0 V)")
    for nom, k in AV[:3]: print(f"  {nom:24s}", f(rango(nudo(.05, 0, **k))))
    print("== B8 como estaba en la v0.86 (+0,25 V en TP12, TP16 a +0,15 V)")
    for nom, k in AV[:3]: print(f"  {nom:24s}", f(rango(nudo(.25, .15, **k))))
    print("== Paso 1 nuevo: TP12 y TP16 a -0,25 V")
    for nom, k in AV: print(f"  {nom:24s}", f(rango(nudo(-.25, -.25, **k))))
    print("== Paso 2 nuevo: 1 mA hacia TP12 con tope de 0,25 V, TP16 a +0,18 V: tension en TP12")
    for nom, k in AV:
        q = rango(forzada(.18, 1000, .25, **k)); print(f"  {nom:24s} {q[0]:.3f} a {q[1]:.3f} V")
    print("== Paso 2, corriente si se llega al tope (0,25 V), por Vf del diodo a 25 C: D21 sano / abierto")
    for vf in (.28, .32, .38, .45): print("  %.2f V: %8.0f / %4.0f uA" % (vf, *(nudo(.25, .18, d21=d)(vf, 25, 2200, 0) for d in (1, 0))))
