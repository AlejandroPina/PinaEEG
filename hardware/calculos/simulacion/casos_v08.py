"""Secuencia analógica de la v0.8, con el modelo corregido. Parte de casos_simple.py y cambia:
- VSYS sale de un TPS7A24 (límite de corriente y caída de ficha) alimentado por las pilas; el convertidor de 3,3 V ya no cuelga de VSYS.
- Búfer de referencia del ADS1299 APAGADO (PD_REFBUF = 0 tras el reinicio) y encendido por programa en tref.
- Desacoplos entre AVDD y AVSS y, a la vez, de cada uno a masa. C56 de 22 uF.
- U5 es un TPS22810: rampa 46,62/22 nF = 2,1 V/ms y descarga de 0,3 k + 2,2 k.
Modelo propio con datos de fichas, no de los fabricantes.
"""
import sys
from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import casos_simple as cs


def u(n, vset=3.85, ilim=0.25, vbt=5.0, tref=None, gnd=3.3, cap=3.3, rdo=1.6, cs_=18, **k):
    f = cs.cir(n, vsys=vbt, cap=cap, rq=2475, **k); t = open(f, encoding="latin1").read()
    def r(a, b):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    r("SB VB VSYS KB 0 SWB", "SB VB VBT KB 0 SWB\nCBT VBT 0 20u\nRBT VBT 0 60\n"
      f"BLDO VBT VSYS I = max(0,min(1,(v(VBT)-4.0)*10))*max(0,min({ilim},min(({vset}-v(VSYS))*5,(v(VBT)-v(VSYS))/{rdo})))\nDLD VSYS VBT DS")
    r("CB VSYS CB1 30u", f"CB VSYS CB1 {cs_}u")
    r("BLS VSYS 0 I = 80m", "BLS VSYS 0 I = 0.1m")
    r("v(EN) > 1 ? 1 : 0", "v(EN) > 1.2 ? 1 : 0"); r("1.72e-6", "2.1e-6")
    r("RRF VRF VREFP 100", f"BRI VRF VREFP I = {'0' if tref is None else f'(time > {tref} ? 1 : 0)*(v(VRF)-v(VREFP))/100'}\nRRI VRF 0 1e6\nRRL VREFP AVSS 1e6")
    r("CRF VREFP CRX 10u", "CRF VREFP CRX 18u")
    if gnd: r("CPP AVDD CPX", f"CGA AVDD 0 {gnd}u\nCGS AVSS 0 {gnd}u\nCPP AVDD CPX")
    open(f, "w", encoding="latin1").write(t); return f


P = cs.PEOR
if __name__ == "__main__":
    L = []
    for v in (3.72, 3.85, 3.95):
        s = str(int(v * 100))
        L += [u(f"a{s}", v, fin=25e-3, ta=24e-3, tref=18e-3), u(f"a{s}_peor", v, fin=25e-3, ta=24e-3, tref=18e-3, i=25e-3, **P), u(f"a{s}_corte", v, vbt=4.14, fin=25e-3, ta=24e-3, tref=18e-3, i=25e-3, **P)]
    for i in (0, 10e-3, 25e-3):  # corriente interna supuesta y reparto de condensadores
        for c, (cc, g) in {"entre": (3.3, 0), "masa": (0.05, 3.3), "ambos": (3.3, 3.3), "doble": (6.6, 6.6)}.items():
            L.append(u(f"i{int(i*1e3)}_{c}", i=i, cap=cc, gnd=g, fin=16e-3))
    for j, k in enumerate((dict(vtc=.65, bfc=300, tc="80n"), dict(vtc=1.45, bfc=60, tc="120n"), dict(e1=3.0, e2=2.0), dict(e1=.2, e2=.1), dict(cp=12, cn=44), dict(ilim=.62, vbt=6.6), dict(cp=20, cn=28))):
        L.append(u(f"t{j}", fin=22e-3, ta=21e-3, i=25e-3, **k))
    L += [u("sin_q7", clamp=False, fin=16e-3)]
    L += [u("apagar", ev="apagar", fin=45e-3), u("apagar_ref", ev="apagar", fin=45e-3, tref=11e-3), u("apagar_i0", ev="apagar", fin=45e-3, i=.2e-3, tref=11e-3), u("pilas", ev="bateria", fin=45e-3, tref=11e-3), u("pilas_i0", ev="bateria", fin=45e-3, i=.2e-3, tref=11e-3)]
    L += [u(f"re{m}", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(32 + m) * 1e-3, tref=11e-3, i=x) for m, x in ((1, 10e-3), (5, 10e-3), (15, 10e-3), (50, 10e-3), (3, .2e-3), (8, .2e-3))]
    L += [u("f_" + a, ev=a, fin=30e-3, tref=11e-3) for a in ("neg_corto", "pos_corto", "neg_abierto", "pos_abierto", "inv_para", "inv_corto", "dig_corto", "neg_muerto", "npn_corto", "pnp_corto", "q7_corto", "q8_corto", "q8_abierto")]
    print(" ".join(L))
