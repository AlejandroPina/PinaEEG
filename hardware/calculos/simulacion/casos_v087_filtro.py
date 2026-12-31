"""Arranque sano visto por el detector de la v0.87 en el circuito analogico completo: lo que llega a U20.4 con U19 saturado en 3,26 V. Tres filtros: nominal, C109 -25 % con toda la ganancia y desviacion en contra, y C109 +25 %. Tambien reencendidos y 25 mA analogicos.
Uso: python casos_v087_filtro.py ; python lanza.py 9 z_x_g_*.cir ; python casos_v087_filtro.py z_x_g_*.txt"""
import sys
if len(sys.argv) > 1:
    import numpy as np
    for f in sys.argv[1:]:
        d = np.loadtxt(f); t = d[:, 0]; m = d[:, 1:6:2]*1e3; i = d[:, 7]*1e3; print(f"{f[6:-4]:12s} filtrado max: nominal {m[:,0].max():3.0f}, rapido y desviado {m[:,1].max():3.0f}, lento {m[:,2].max():3.0f} mV (U20 corta entre 396 y 404); I pico {i.max():.0f} mA; > 50 mA durante {np.trapezoid((i > 50)*1., t)*1e3:.1f} ms")
    raise SystemExit
import casos_v08 as c8
from casos_v087_analogica import x
def g(n, **k):
    f = x("g_" + n, **k); t = open(f, encoding="latin1").read(); I = "(v(VANA)-v(VINV))/4.901"; r = ".options reltol"; assert t.count(r) == 1
    t = t.replace(r, f"BG1 G1 0 V = max(0, min(3.26, 20*{I}))\nBG2 G2 0 V = max(0, min(3.26, 20.2*(1.02*{I}+1.01m)))\nBG3 G3 0 V = v(G1)\n" + "\n".join(f"R{a}1 G{a} F{a} {ra}k\nR{a}2 F{a} 0 {rb}k\nCF{a} F{a} 0 {c}u" for a, ra, rb, c in ((1, 66.5, 66.5, .47), (2, 65.835, 67.165, .3525), (3, 66.5, 66.5, .5875))) + f"\nBG4 G4 0 V = {I}\n" + r)
    v = "v(NIN) v(AVSS) v(AVDD) v(DVDD) v(VSYS) v(VPI) v(NEG) i(VRP) i(VB) v(VANA) v(ENP)"; assert t.count(v) == 2
    open(f, "w", encoding="latin1").write(t.replace(v, "v(F1) v(F2) v(F3) v(G4)")); return f
P = c8.P; b = dict(ta=39e-3, fin=40e-3, tref=11e-3)
L = [g("nom", **b), g("i25", i=25e-3, **b), g("peor", i=25e-3, **b, **P), g("dig10", dig=10, i=25e-3, **b), g("vbt410", vbt=4.10, i=25e-3, **b, **P), g("i25_0C", i=25e-3, temp=0, vto=1.45, **b)]
L += [g(f"re{m}", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(32+m)*1e-3, tref=11e-3, i=25e-3) for m in (1, 5, 50)]
print(" ".join(L))
