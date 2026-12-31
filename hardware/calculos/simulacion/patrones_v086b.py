"""B8 y B9 con fuentes reales, v0.86. Sustituye al paso 2 de patrones_v086.py, que daba TP16 por impuesto.
Nudos: n = TP12, s = TP16. De n salen R176, D21, D7 (hacia s) y una fuga; de s salen R77, R81+R82 (156k) y D6. D6, D7 y D21 llevan Vf independientes (0,28 a 0,45 V a 0,1 A).
Fuente: tension vf con limite +-lim; "suelto" = solo un voltimetro. Uso: python patrones_v086b.py"""
import itertools, numpy as np
from scipy.optimize import brentq
from fuga_v086 import isat, K, N
VF = (.28, .32, .38, .45); T = (15, 25, 35)
def dio(vf, tc): i0 = isat(vf, tc)*1e6; vt = N*K*(tc + 273.15); return lambda v: i0*np.expm1(np.clip(v/vt, -80, 80))
def placa(c, d21=1, r176=1, rp=None, fu=0):
    v21, v7, v6, tc, e176, e77 = c; D21, D7, D6 = dio(v21, tc), dio(v7, tc), dio(v6, tc)
    a = lambda n, s: (n/(2200*e176)*1e6 if r176 else 0) + d21*D21(n) + D7(n - s) + (n/rp*1e6 if rp else 0) + fu
    b = lambda n, s: s/(2200*e77)*1e6 + s/156e3*1e6 + D6(s) - D7(n - s)
    return a, b
def nudo(f, consigna, lim):
    """tension que deja la fuente: la consigna si puede, si no la que da el limite. consigna None = suelto"""
    if consigna is None: return brentq(f, -1, 1, xtol=1e-10)
    i = f(consigna)
    if abs(i) <= lim: return consigna
    return brentq(lambda v: f(v) - np.sign(i)*lim, -1, 1, xtol=1e-10)
def mide(ab, c12, c16, lim=1000):
    a, b = ab; n = 0.
    g = lambda s: nudo(lambda n: a(n, s), c12, lim)
    h = lambda s: b(g(s), s)
    s = nudo(h, c16, lim); n = g(s); return n, s, a(n, s), h(s)
COMB = [(*v, t, e1, e2) for v in itertools.product(VF, repeat=3) for t in T for e1 in (.99, 1.01) for e2 in (.99, 1.01)]
def metodo(c, rng, k16=tuple(x/100 for x in range(1, 17)), tope=.25, limA=1000, **kw):
    """Paso 1: TP12 y TP16 a -0,25 V: R176. Paso 2a: los dos a la misma tension: curva I(TP16). Paso 2b: solo TP12, TP16 con voltimetro: I(D21) = I - V/R176 - curva(V16)"""
    ab = placa(c, **kw); mv = lambda v: v*(1 + rng.uniform(-.001, .001)) + rng.uniform(-.3e-3, .3e-3); mi = lambda i: i*(1 + rng.uniform(-.005, .005)) + rng.uniform(-.2, .2)
    n, s, i12, _ = mide(ab, -.25, -.25, limA)
    if n > -.249 or s > -.249: return dict(est="paso 1: corto")
    i1 = -mi(i12); g = i1/-mv(n)          # uA/V
    if i1 > 145 or i1 < 40: return dict(est="paso 1: corto o fuga" if i1 > 145 else "paso 1: abierta", i1=i1)
    if i1 < 100: return dict(est="paso 1: indeterminado", i1=i1)
    cur = [(0, 0)]
    for v in k16:
        n, s, _, i16 = mide(ab, v, v, limA)
        if s < v - 1e-4 or n < v - 1e-4: break
        cur.append((mv(s), mi(i16)))
    n, s, i12, _ = mide(ab, tope, None, limA); vn, vs, i = mv(n), mv(s), mi(i12); cur = np.array(cur)
    ia = np.interp(vs, cur[:, 0], cur[:, 1]) if len(cur) > 1 and vs <= cur[-1, 0] else None
    if ia is None: return dict(est="indeterminado: TP16 fuera de la curva", i1=i1, vs=s)
    resto = i - vn*g; i21 = resto - ia
    return dict(i1=i1, i21=i21, frac=i21/max(resto, 1e-9), vs=s, vn=n, est="D21 conduce" if i21 > 30 else "D21 abierto" if i21 < 12 else "indeterminado")
if __name__ == "__main__":
    print("== Metodo anterior: 1 mA a TP12 con tope de 0,25 V, TP16 a +0,18 V con limite de 1 mA.")
    for nom, k in (("sano", {}), ("D21 abierto", dict(d21=0))):
        q = [mide(placa(c, **k), .25, .18) for c in COMB]; mal = [z for z in q if z[1] < .179]; print(f"  {nom}: TP16 no llega a la consigna en {len(mal)/len(q):.0%} de las combinaciones (minimo {min(z[1] for z in q):.3f} V); TP12 entre {min(z[0] for z in q):.3f} y {max(z[0] for z in q):.3f} V; TP12 de 0,10 a 0,20 V en {sum(.1 <= z[0] <= .2 for z in q)/len(q):.0%}")
        ok = [z for z in q if z[1] >= .179]; print(f"     y con las dos consignas cumplidas o TP12 en su limite: {len(ok)/len(q):.0%}, de ellas TP12 de 0,10 a 0,20 V en {sum(.1 <= z[0] <= .2 for z in ok)/max(1,len(ok)):.0%}")
    rng = np.random.default_rng(1); print("== Metodo nuevo, con errores de 0,1 %% + 0,3 mV y 0,5 %% + 0,2 uA; fuga de +-2 uA hacia TP12. %d combinaciones" % len(COMB))
    for nom, k in (("sano", {}), ("D21 abierto", dict(d21=0)), ("R176 abierta", dict(r176=0)), ("fuga de 10 k", dict(rp=1e4)), ("fuga de 1 k", dict(rp=1e3)), ("corto de 47 ohm", dict(rp=47)), ("corto de 1 ohm", dict(rp=1))):
        q = [metodo(c, rng, fu=rng.uniform(-2, 2), **k) for c in COMB]; e = {}
        for z in q: e[z["est"]] = e.get(z["est"], 0) + 1
        h = [z for z in q if "i21" in z]; s = "; ".join(f"{a} {b/len(q):.1%}" for a, b in sorted(e.items(), key=lambda x: -x[1])); i1 = [z["i1"] for z in q if "i1" in z]
        print(f"  {nom:16s} {s}" + (f" | paso 1 {min(i1):.0f} a {max(i1):.0f} uA" if i1 else "") + (f" | I(D21) {min(z['i21'] for z in h):.0f} a {max(z['i21'] for z in h):.0f} uA, fraccion {min(z['frac'] for z in h):.2f} a {max(z['frac'] for z in h):.2f}; TP16 max {max(z['vs'] for z in h):.3f} V, TP12 {min(z['vn'] for z in h):.3f} a {max(z['vn'] for z in h):.3f}" if h else ""))
