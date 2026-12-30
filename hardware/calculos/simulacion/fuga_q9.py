"""SUSTITUIDO por fuga_v086.py: aqui falta la corriente de +3V3 hacia AVSS. Carga lenta de VNEG_F con el inversor en corto y Q9 apagado. Circuito reducido, hasta regimen (60 s). Uso: python fuga_q9.py
Corriente que entra en VNEG_F: fuga de Q9 (ficha AO3400A p. 2: 1 uA a 25 C, 5 uA a 55 C, ambos a 30 V) + patilla EN de U12 (ficha TPS723 p. 6: 2 uA maximo; se supone que sale toda por IN).
Salidas: D21 a masa y D7 hacia AVSS. Diodo "limite": 0,45 V a 0,1 A, peor que los 0,32 V de la 1N5819HW. Los modelos de diodo a corrientes de uA no estan garantizados por ficha: por eso se busca tambien la corriente que daria +0,3 V."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
K = 8.617e-5; N = 1.02; EG = .69; XTI = 2
def isat(vf, t): i0 = .1/np.expm1((vf - .1*.3)/(N*K*300.15)); a = t/300.15; return i0*a**(XTI/N)*np.exp(EG/(N*K*300.15)*(1 - 1/a))
def d(v, i, t): return i*np.expm1(np.clip(v/(N*K*t), -50, 60))
def regimen(iu, vf, tc, d21=1, d7=1, vsys=3.85, rb=2200):
    t = tc + 273.15; i = isat(vf, t)
    def f(x):
        n, s = x; j7 = d7*d(n - s, i, t)
        return [iu*1e-6 - d21*d(n, i, t) - j7, j7 + (vsys - s)/155.6e3 - s/rb - d(s, i, t)]
    # x: VNEG_F y AVSS. C77 1,5 uF efectivos (hasta 2,2); AVSS 39 uF
    q = solve_ivp(lambda _, x: [f(x)[0]/1.5e-6, f(x)[1]/39e-6], (0, 60), [0, 0], method="LSODA", rtol=1e-8, atol=1e-10)
    assert q.success; g = f(q.y[:, -1]); assert abs(g[0]) < 1e-3*iu*1e-6 + 1e-9, (iu, vf, tc, g)
    v = q.y[0]; return v[-1], q.y[1, -1], float(np.interp(.9*v[-1], v, q.t))
if __name__ == "__main__":
    print("VNEG_F en regimen (V) / tiempo hasta el 90 % (s)")
    for vf, nd in ((.32, "0,32 V a 0,1 A"), (.45, "0,45 V a 0,1 A")):
        for c, (a, b) in {"D21 y D7": (1, 1), "sin D21": (0, 1), "sin D7": (1, 0)}.items():
            for tc in (0, 25, 50):
                r = [regimen(i, vf, tc, a, b) for i in (3, 7, 20, 100)]
                h = lambda li: regimen(10**li, vf, tc, a, b)[0] - .3
                lim = f"{10**brentq(h, 0, 4, xtol=1e-3):.0f}" if h(4) > 0 else "mas de 10000"
                print(f"  {nd}, {c:8s}, {tc:2d} C: " + "; ".join(f"{i} uA {v:.3f} / {q:.2f}" for i, (v, _, q) in zip((3, 7, 20, 100), r)) + f"; +0,3 V con {lim} uA; AVSS {r[1][1]:.3f}")
    print("sin ningun diodo, 7 uA:", round(1.5e-6*.3/7e-6*1e3), "ms hasta +0,3 V")
