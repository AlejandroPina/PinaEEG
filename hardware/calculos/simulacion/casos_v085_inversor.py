"""Inversor en corto con el ESP32 parado, v0.85. Corrige sobre la v0.84 el modelo de Q9: W = L = 1 (antes W = 100 um: capacidades de puerta casi nulas, 0,06 pF), sin duplicar su diodo interno,
capacidades de ficha (Ciss 630, Crss 50, Coss 75 pF) y una fuga anadida entre drenador y surtidor. Barre el limite de U14: 0,25 / 0,41 / 0,62 A.
Uso: python casos_v085_inversor.py ; python lanza.py 10 z_x_v85*.cir ; python analiza_v085.py z_x_v85*.txt"""
from casos_v084_analogica import x

def z(n, fuga=0, **k):
    k.setdefault("vto", 1.1); f = x("v85" + n, **k); t = open(f, encoding="latin1").read()
    def r(a, b):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    r("MQ9 NEG 0 NQ NQ AO34\n", "MQ9 NEG 0 NQ NQ AO34 W=1 L=1\n"); r(f".model AO34 NMOS(Level=1 Vto={k['vto']} Kp=20 Rd=0.02 Cgso=600p Cgdo=70p)", f".model AO34 NMOS(Level=1 Vto={k['vto']} Kp=20 Rd=0.02 Cgso=580p Cgdo=50p Is=1e-30)\nCDSQ NEG NQ 25p")
    if fuga: r("DQ9 NQ NEG DB", f"DQ9 NQ NEG DB\nBQ9L NEG NQ I = {fuga}u*tanh(v(NEG,NQ)/0.05)")
    r("i(VRP) i(VB) v(VANA) v(ENP)\n.tran", "i(VRP) i(VB) v(VANA) v(VINV)\n.tran"); r("i(VRP) i(VB) v(VANA) v(ENP)\n.endc", "i(VRP) i(VB) v(VANA) v(VINV)\n.endc")
    open(f, "w", encoding="latin1").write(t); return f

if __name__ == "__main__":
    L = []
    for lim in (.25, .41, .62):
        I = dict(ev="inv_corto", lim=lim, fin=40e-3, tref=11e-3, fuga=7); m = f"{lim*1000:.0f}"
        L += [z(f"_{m}_{T}C", temp=T, **I) for T in (0, 27, 50)] + [z(f"_{m}_vto065_50C", temp=50, vto=.65, **I), z(f"_{m}_vto145_0C", temp=0, vto=1.45, **I), z(f"_{m}_previo_0C", temp=0, ev="inv_corto", ta=1e-6, lim=lim, fin=40e-3, fuga=7)]
    L += [z("_620_sinD21_0C", temp=0, d21=False, ev="inv_corto", lim=.62, fin=40e-3, tref=11e-3, fuga=7), z("_620_sinD20_0C", temp=0, d20=False, ev="inv_corto", lim=.62, fin=40e-3, tref=11e-3, fuga=7), z("_nom", fin=25e-3, ta=24e-3, tref=18e-3)]
    import casos_v08 as c8; L += [z("_corte_vto145_0C", vbt=4.10, i=25e-3, vto=1.45, temp=0, fin=25e-3, ta=24e-3, tref=18e-3, **c8.P)]
    print(" ".join(L))
