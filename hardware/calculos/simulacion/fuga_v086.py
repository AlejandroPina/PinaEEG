"""Regimen de VNEG_F con el inversor en corto, v0.86. Sustituye a fuga_q9.py, que omitia la corriente de +3V3 hacia AVSS. Uso: python fuga_v086.py
Incognitas: VNEG_F (n) y AVSS (s). Balance:
  n: Q9 (iq, solo mientras VNEG > n) + U12 (iu) = D21 + D7 (hacia AVSS) + R176
  s: D7 + VSYS por R173/R174 (155,6k) + U9.6 por R117/R118/R148 = R77 (2,2k) + R81/R82 (156k) + D6
Las corrientes iq e iu son hipotesis, NO cotas de ficha: Q9 da 5 uA a 55 C y 30 V; U12 da 2 uA en EN con entrada negativa. Se barren. Fugas de D16 y D17 (hacia masa) despreciadas: solo ayudan."""
import numpy as np
from scipy.optimize import brentq
K = 8.617e-5; N = 1.02; EG = .69; XTI = 2
def isat(vf, tc): i0 = .1/np.expm1((vf - .03)/(N*K*300.15)); a = (tc + 273.15)/300.15; return i0*a**(XTI/N)*np.exp(EG/(N*K*300.15)*(1 - 1/a))
GPIO = {"alta impedancia": (3.41, 250e3), "a nivel alto": (3.41, 150e3), "a nivel bajo o sin +3V3": (0, 150e3)}
def regimen(iq, iu=2, vf=.45, tc=0, d21=1, d7=1, d6=1, r176=2200, vsys=3.96, gpio="a nivel alto", vneg=.55, fugaint=0):
    t = tc + 273.15; i = isat(vf, tc); vt = N*K*t; e = lambda v: i*np.expm1(np.clip(v/vt, -60, 60)); v3, r3 = GPIO[gpio]
    def av(n):  # AVSS que cumple el nudo s
        return brentq(lambda s: d7*e(n - s) + (vsys - s)/155.6e3 + (v3 - s)/r3 + fugaint*1e-6 - s/2200 - s/156e3 - d6*e(s), -1, 3)
    def f(n): return iq*1e-6*np.tanh((vneg - n)/.05) + iu*1e-6 - d21*e(n) - d7*e(n - av(n)) - (n/r176 if r176 else 0)
    n = brentq(f, -.5, 3, xtol=1e-9); return n, av(n)
if __name__ == "__main__":
    print("== Contraste con ChatGPT (sin R176, VSYS 3,85, 3,3 V en alta impedancia, 7 uA):"); GPIO["c"] = (3.3, 250e3)
    for v in (3.85, 1.6): print(f"  VSYS {v}: D21 sana %.4f / %.4f; abierta %.4f / %.4f" % (*regimen(5, vsys=v, gpio="c", r176=0, vneg=9), *regimen(5, vsys=v, gpio="c", r176=0, d21=0, vneg=9)))
    print("== VNEG_F / AVSS (V). Peor de VSYS 1,6 a 3,96, +3V3 presente o no y U9.6 en cualquier estado; diodos de 0,45 V; Q9 + 2 uA de U12")
    def peor(**k): return max((regimen(vsys=v, gpio=g, **k) for v in (1.6, 3.0, 3.96) for g in list(GPIO)[:3]), key=lambda x: x[0])
    for r in (0, 10e3, 4.7e3, 2.2e3):
        for nom, k in (("todo sano", {}), ("sin D21", dict(d21=0)), ("sin D21 ni D7", dict(d21=0, d7=0)), ("sin D6", dict(d6=0)), ("sin D21, VNEG a 1,1 V (sin D20)", dict(d21=0, vneg=1.1))):
            q = []
            for tc in (0, 50):
                q.append(f"{tc} C: " + ", ".join("%d uA %.3f/%.3f" % (iq, *peor(iq=iq, tc=tc, r176=r, **k)) for iq in (5, 20, 50)))
            try: lim = f"{brentq(lambda x: peor(iq=x, tc=0, r176=r, **k)[0] - .3, .01, 5e4):.0f} uA de Q9"
            except ValueError: lim = "VNEG_F no llega" if peor(iq=5e4, tc=0, r176=r, **k)[0] < .3 else "ya con 0 uA"
            print(f"  R176 {r/1e3 or 'sin'}{'k' if r else ''}, {nom}: " + "; ".join(q) + f"; +0,3 V a 0 C: {lim}")
    print("== Peor estado de U9.6, sin R176, sin D21, 0 C:", "; ".join("%s %.3f/%.3f" % (g, *regimen(5, d21=0, r176=0, gpio=g)) for g in list(GPIO)[:3]))
    print("== AVSS con 20 uA mas desde las cargas internas:", "%.3f/%.3f" % regimen(5, fugaint=20))
    print("== Coste de R176 = 2,2k: %.2f mA, %.1f mW" % (3.75/2.2, 3.75**2/2.2))
    print("== Prueba de D21 (B8): TP12 a +0,25 V, TP16 a +0,15 V, 25 C. Corriente que da la fuente de TP12, uA")
    for vf in (.32, .45):
        i = isat(vf, 25); e = lambda v: i*np.expm1(v/(N*K*298.15))*1e6; print(f"  diodos de {vf} V: D21 sana {.25/2200*1e6 + e(.25) + e(.1):.0f} (serie de 0,3 ohm sin contar); D21 abierta {.25/2200*1e6 + e(.1):.0f}")
