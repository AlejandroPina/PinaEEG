"""Secuencia analogica de la v0.82 sobre el modelo de la v0.81: EN de U12 por 47k/100k (enciende con VANA > 2,35 V), C74 y C86 de 22 uF (14 efectivos)
y U18 (TPS3700, 24 us tipicos): si +2,5 V pasa de 2,70 V apaga y ENCLAVA; si -2,5 V baja de unos -2,82 V apaga lo analogico. El modelo enclavado deja VSYS encendida (peor caso). u18=False repite sin vigilante.
Uso: python casos_v082_analogica.py ; python lanza.py 12 *.cir ; python analiza_v08.py *.txt"""
import casos_v08 as c8
from casos_v081_analogica import z

def w(n, u18=True, von=2.35, k18=1, **k):
    f = z(n, **k); t = open(f, encoding="latin1").read()
    def r(a, b):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    r("v(VANA) > 1.5 ? 1 : 0", f"v(VANA) > {von} ? 1 : 0"); r("CIN VINV CI1 8u", "CIN VINV CI1 14u"); r("CU7 U7I CU8 8u", "CU7 U7I CU8 14u")
    if u18:
        r("BON ON 0 V = v(EN) > 1.2 ? 1 : 0", f"""BL0 L0 0 V = (v(AVDD)*10/67.6 > 0.4 || v(L1) > 0.5) ? 1 : 0
RL0 L0 L1 {24*k18/.693:.4g}k
CL1 L1 0 1n
BT0 T0 0 V = ((v(VSYS)*75+v(AVSS)*80.6)/155.6 < 0.394) ? 1 : 0
RT0 T0 T1 {24*k18/.693:.4g}k
CT1 T1 0 1n
BON ON 0 V = (v(EN) > 1.2 && v(T1) < 0.5 && v(L1) < 0.5) ? 1 : 0""")
    open(f, "w", encoding="latin1").write(t); return f

if __name__ == "__main__":
    P = c8.P
    L = [w("nom", fin=25e-3, ta=24e-3, tref=18e-3), w("peor", fin=25e-3, ta=24e-3, tref=18e-3, i=25e-3, **P), w("corte", vbt=4.10, fin=25e-3, ta=24e-3, tref=18e-3, i=25e-3, **P),
         w("vs372", vset=3.72, fin=25e-3, ta=24e-3, tref=18e-3, i=25e-3), w("vs395", vset=3.95, fin=25e-3, ta=24e-3, tref=18e-3, i=10e-3),
         w("t0", fin=22e-3, ta=21e-3, i=25e-3, vtc=.65, bfc=300, tc="80n"), w("t1", fin=22e-3, ta=21e-3, i=25e-3, vtc=1.45, bfc=60, tc="120n")]
    for vo in (2.35, .6):      # EN de U12 al bajar: la ficha solo dice entre 0,4 y 1,5 V en la patilla
        L += [w(f"apagar_{vo}", von=vo, ev="apagar", fin=45e-3, tref=11e-3), w(f"apagar_i0_{vo}", von=vo, ev="apagar", fin=45e-3, i=.2e-3, tref=11e-3),
              w(f"pilas_{vo}", von=vo, vpwr_dreno=True, ev="bateria", fin=45e-3, tref=11e-3), w(f"pilas_i0_{vo}", von=vo, vpwr_dreno=True, ev="bateria", fin=45e-3, i=.2e-3, tref=11e-3)]
    L += [w(f"re{m}", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(32+m)*1e-3, tref=11e-3, i=10e-3) for m in (1, 5, 15, 50)]
    L += [w("f_" + a, ev=a, fin=30e-3, tref=11e-3) for a in ("neg_corto", "pos_corto", "neg_abierto", "pos_abierto", "inv_para", "inv_corto", "dig_corto", "q7_corto", "q8_abierto", "neg_muerto")]
    L += [w(f"f_{a}_sin", u18=False, ev=a, fin=30e-3, tref=11e-3) for a in ("neg_corto", "pos_corto")] + [w(f"f_{a}_x4", k18=4, ev=a, fin=30e-3, tref=11e-3) for a in ("neg_corto", "pos_corto")]
    L += [w(f"previo_{a}", ev=a, ta=1e-6, fin=30e-3) for a in ("neg_corto", "pos_corto")]
    print(" ".join(L))
