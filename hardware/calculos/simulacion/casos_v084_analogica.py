"""Secuencia analogica de la v0.84. Sobre la v0.83: Q9 (AO3400A) entre el inversor y R75, sin restos de U7 (R87 a R89), diodos ajustados a fichas y R175 = 10 ohm 1 W.
D21 y D6: Is ajustado a 0,32 V a 0,1 A (maximo de la 1N5819HW de Diodes, p. 2); D20: curva tipica de la SS34 de Vishay (fig. 3). Las piezas de la lista son de otras marcas.
Uso: python casos_v084_analogica.py ; python lanza.py 14 z_x_*.cir ; python analiza_v084.py z_x_*.txt"""
import casos_v08 as c8
from casos_v083_analogica import y

def x(n, q9="si", temp=27, vto=1.1, d20=True, d21=True, r175="10", dig=2, lim=None, extra="", falla=None, **k):
    f = y("x_" + n, **k); t = open(f, encoding="latin1").read()
    def r(a, b):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    r(".model DS D(Is=2e-7 N=1.05 Rs=0.3 Cjo=10p)", ".model DS D(Is=5e-7 N=1.02 Rs=0.3 Cjo=10p Eg=0.69 Xti=2)"); r(".model DSB D(Is=1e-5 N=1.05 Rs=0.05)", ".model DSB D(Is=1.3e-6 N=1 Rs=0.05 Eg=0.69 Xti=2)")
    q = {"si": f"MQ9 NEG 0 NQ NQ AO34\n.model AO34 NMOS(Level=1 Vto={vto} Kp=20 Rd=0.02 Cgso=600p Cgdo=70p)\nDQ9 NQ NEG DB", "corto": "RQ9 NQ NEG 0.03", "abierto": "RQ9 NQ NEG 1e9", "solo_diodo": "DQ9 NQ NEG DB"}[q9]
    r("RF NEG NIN ", q + "\nRF NQ NIN ")
    r("DK1 NEG 0 DSB", {True: "DK1 NEG 0 DSB", False: "* sin D20", "corto": "RK1 NEG 0 0.1"}[d20]); r("DK2 NIN 0 DS\n", {True: "DK2 NIN 0 DS\n", False: "", "corto": "RK2 NIN 0 0.1\n"}[d21])
    r("RBD DVDD 0 2.2k\n", ""); r("REN1 AVDD ENP 10k", "REN1 AVDD ENP 100meg"); r("REN2 ENP 0 10k", "REN2 ENP 0 100meg"); r("RDVA AVDD DVDD 10", f"RDVA AVDD DVDD {r175}"); r("I = 2m*max(0, min(1, v(DVDD)/1.5))", f"I = {dig}m*max(0, min(1, v(DVDD)/1.5))")
    if lim: r("min(0.25,min((3.85", f"min({lim},min((3.85")
    if falla: r("SA VINV NEG FA 0 SWF", f"SA {falla} FA 0 SWF")
    r(".options reltol", f".temp {temp}\n{extra}\n.options reltol"); r("i(VRN)", "v(NEG)") if t.count("i(VRN)") == 1 else None
    t = t.replace("i(VRN)", "v(NEG)").replace(f"z_y_x_{n}.txt", f"z_x_{n}.txt"); g = f"z_x_{n}.cir"; open(g, "w", encoding="latin1").write(t); return g

if __name__ == "__main__":
    P = c8.P; b = dict(fin=25e-3, ta=24e-3, tref=18e-3); e = dict(fin=30e-3, tref=11e-3); I = dict(ev="inv_corto", lim=.41, **e); V = dict(ev="inv_corto", ta=1e-6, lim=.41, fin=30e-3)
    L = [x("nom", **b)] + [x(f"nom_{T}C", temp=T, **b) for T in (0, 50)] + [x("nom_dig10", dig=10, **b), x("peor", i=25e-3, **b, **P), x("corte", vbt=4.10, i=25e-3, **b, **P), x("corte_vto145_0C", vbt=4.10, i=25e-3, vto=1.45, temp=0, **b, **P),
         x("t0", fin=22e-3, ta=21e-3, i=25e-3, vtc=.65, bfc=300, tc="80n"), x("t1", fin=22e-3, ta=21e-3, i=25e-3, vtc=1.45, bfc=60, tc="120n")]
    L += [x("apagar", ev="apagar", fin=45e-3, tref=11e-3), x("apagar_i0", ev="apagar", fin=45e-3, i=.2e-3, tref=11e-3), x("pilas", vpwr_dreno=True, ev="bateria", fin=45e-3, tref=11e-3), x("pilas_i0", vpwr_dreno=True, ev="bateria", fin=45e-3, i=.2e-3, tref=11e-3)]
    L += [x(f"re{m}", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(32+m)*1e-3, tref=11e-3, i=10e-3) for m in (1, 5, 15, 50)]
    for T in (0, 10, 27, 50): L += [x(f"inv_{T}C", temp=T, **I), x(f"inv_previo_{T}C", temp=T, **V), x(f"inv_sinQ9_{T}C", temp=T, q9="corto", **I)]
    L += [x("inv_vto065_0C", vto=.65, temp=0, **I), x("inv_vto065_50C", vto=.65, temp=50, **I), x("inv_sinD20_0C", d20=False, temp=0, **I), x("inv_sinD21_0C", d21=False, temp=0, **I), x("inv_sinD20_sinD21_0C", d20=False, d21=False, temp=0, vto=.65, **I)]
    L += [x("q9_abierto", q9="abierto", **b), x("q9_solo_diodo", q9="solo_diodo", i=25e-3, **b), x("d20_corto", d20="corto", **b), x("d21_corto", d21="corto", **b)]
    L += [x("dvdd_corto", ev="inv_corto", falla="DVDD 0", **e), x("dvdd_corto_vs395", ev="inv_corto", falla="DVDD 0", vset=3.95, **e), x("dvdd_corto_previo", ev="inv_corto", ta=1e-6, falla="DVDD 0", fin=30e-3), x("r175_abierta", r175="1e9", **b)]
    L += [x("f_" + a, ev=a, **e) for a in ("neg_corto", "pos_corto", "neg_abierto", "pos_abierto", "inv_para", "q7_corto", "q8_abierto", "neg_muerto")] + [x(f"f_{a}_x4", k18=4, ev=a, **e) for a in ("neg_corto", "pos_corto")] + [x(f"previo_{a}", ev=a, ta=1e-6, fin=30e-3) for a in ("neg_corto", "pos_corto")]
    print(" ".join(L))
