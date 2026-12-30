"""Secuencia analogica de la v0.83. Sobre la v0.82: C77 = 2,2 uF (1,5 efectivos; antes 8 por error), sin U7: DVDD sale de +2,5 V por 10 ohm,
y dos Schottky a masa en VNEG (3 A) y VNEG_F (B5819W) contra el inversor en corto. El enclavado de U18 aqui es ideal: el real se prueba en casos_v083_corte.py.
Uso: python casos_v083_analogica.py ; python lanza.py 12 *.cir ; python analiza_v08.py *.txt"""
import re, casos_v08 as c8
from casos_v082_analogica import w

def y(n, cp="1n", u7=False, pinzas=True, **k):
    f = w("y_" + n, **k); t = open(f, encoding="latin1").read()
    def r(a, b):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    r("CNI NIN CN1 8u", "CNI NIN CN1 1.5u\nRNW VSYS AVSS 155.6k" + ("\n.model DSB D(Is=1e-5 N=1.05 Rs=0.05)\nDK1 NEG 0 DSB\nDK2 NIN 0 DS" if pinzas else ""))
    r("v(AVDD)*10/67.6 > 0.4", "v(PWIN) > 0.4"); r("CL1 L1 0 1n", f"CL1 L1 0 1n\nRPW1 AVDD PWIN 57.6k\nRPW2 PWIN 0 10k\nCPW PWIN 0 {cp}")
    if not u7:
        t, m = re.subn(r"^(RU7|CU7|RCU|BDV|DRD|DRS|BDD) .*\n", "", t, flags=re.M); assert m == 7, m
        r("CDV DVDD CDX 5u", "RDVA AVDD DVDD 10\nCDV DVDD CDX 5u")
    elif k.get("ev") == "dig_corto": r("SA VANA DVDD", "SA U7I DVDD")
    open(f, "w", encoding="latin1").write(t); return f

if __name__ == "__main__":
    P = c8.P; b = dict(fin=25e-3, ta=24e-3, tref=18e-3); e = dict(fin=30e-3, tref=11e-3)
    L = [y("nom", **b), y("peor", i=25e-3, **b, **P), y("corte", vbt=4.10, i=25e-3, **b, **P), y("vs372", vset=3.72, i=25e-3, **b), y("vs395", vset=3.95, **b),
         y("t0", fin=22e-3, ta=21e-3, i=25e-3, vtc=.65, bfc=300, tc="80n"), y("t1", fin=22e-3, ta=21e-3, i=25e-3, vtc=1.45, bfc=60, tc="120n")]
    L += [y("apagar", ev="apagar", fin=45e-3, tref=11e-3), y("apagar_i0", ev="apagar", fin=45e-3, i=.2e-3, tref=11e-3), y("pilas", vpwr_dreno=True, ev="bateria", fin=45e-3, tref=11e-3),
          y("pilas_i0", vpwr_dreno=True, ev="bateria", fin=45e-3, i=.2e-3, tref=11e-3)]
    L += [y(f"re{m}", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(32+m)*1e-3, tref=11e-3, i=10e-3) for m in (1, 5, 15, 50)]
    L += [y("f_" + a, ev=a, **e) for a in ("neg_corto", "pos_corto", "neg_abierto", "pos_abierto", "inv_para", "inv_corto", "q7_corto", "q8_abierto", "neg_muerto")]
    L += [y(f"f_{a}_x4", k18=4, ev=a, **e) for a in ("neg_corto", "pos_corto")] + [y(f"f_pos_corto_{c}_x{q}", cp=c, k18=q, ev="pos_corto", **e) for c in ("3.3n", "10n") for q in (1, 4)] + [y("f_inv_corto_sin", pinzas=False, ev="inv_corto", **e), y("f_dig_corto_conU7", u7=True, ev="dig_corto", vset=3.96, **e)]
    L += [y(f"previo_{a}", ev=a, ta=1e-6, fin=30e-3) for a in ("neg_corto", "pos_corto", "inv_corto")]
    print(" ".join(L))
