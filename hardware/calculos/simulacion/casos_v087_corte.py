"""Corte de U11 por sobrecorriente, v0.87: circuito real, sin memoria ideal. Sobre casos_v084_corte.py (pilas, U3, U17, U14, U4, U5, U18, SW4).
R177 (1 ohm) + R73 (3,9 ohm); U19 (INA180A1) desde +3V3: x20, saturado en +3V3 - 30 mV y muerto por debajo de 2,7 V (peor caso); R181/R182 y C109 = filtro; U20 (TPS3700) desde VBAT:
canal B -> ILIM_N -> D23 (AN_ON) y D24 (PWR_EN); canal A -> AN_ON si +3V3 < 2,95 V. La entrada de U11 se representa por su carga equivalente: rf = 12 ohm (U11) + 4,7 (R75) + cortocircuito;
cref = condensadores de VNEG y -2,5 V vistos desde la entrada. Averias: masa (INV_IN a GND), vaout (V+ con OUT, por D20), rNN. p33 = tension a la que se hunde +3V3 en la averia 'p33'.
Uso: python casos_v087_corte.py ; python lanza.py 12 w_*.cir ; python analiza_v087_corte.py w_*.txt"""
from casos_v084_corte import c as c4
def w(n, av="", lim=.41, previo=False, i=.0125, ck=1, vth=.4, eg=1, vos=0, d23="ok", d24="ok", sal=True, canalA=True, cref=45, vb=5, btn="0 0 5m 0 5.001m 1 8m 1 8.001m 0", fin=100e-3, p33=None, rebote=False, ta=40e-3, ina=True, k18=1, **k):
    f = c4("w_" + n, vb=f"PWL(0 0 10u {vb})", btn=btn, fin=fin, paso="2u", ta=1e-6 if previo else ta, **k); t = open(f, encoding="latin1").read()
    def r(a, b):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    r("min(0.41, min((3.85", f"min({lim}, min((3.85")
    r("RI1 VANA INV_IN 4.7", "RSH VANA INVS 1\nRI1 INVS INV_IN 3.9\nRCR INV_IN CRX 12\n" + f"CCR CRX 0 {cref}u"); r("BI1 INV_IN 0 I = 17m*min(1,max(0,v(INV_IN)-1))", f"BI1 INV_IN 0 I = {i}*min(1,max(0,v(INV_IN)-1))")
    D = {"ok": "D{0} {1} ILIM DX", "abierto": "* D{0} abierto", "corto": "RD{0} {1} ILIM 0.1"}
    x = f"""BINA IMO 0 V = {f'(v(P33) > 2.7 ? 1 : 0)*max(0.005, min(v(P33)-0.03, 20*{eg}*(v(VANA)-v(INVS)+{vos})))' if ina else '0.005'}
ROI IMO IMON 50
R181 IMON IMF 66.5k
R182 IMF 0 66.5k
C109 IMF 0 {.47*ck}u
BI20 I0 0 V = (v(IMF) > (v(I1) > 0.5 ? {vth}-0.0055 : {vth}) && v(RD) > 0.5) ? 1 : 0
RI20 I0 I1 {18e-6*k18*1e6/.693:.4g}k
CI20 I1 0 1n
SI20 ILIM 0 {'I1' if sal else '0'} 0 SWA
CIL ILIM 0 20p
RIL ILIM 0 1e9
{D[d23].format(23, 'AN_ON')}
{D[d24].format(24, 'PWR_EN')}
BA20 M0 0 V = (v(P33)*10/74.9 < 0.394 && v(VBAT) > 1.8) ? {1 if canalA else 0} : 0
RA20 M0 M1 {24e-6*1e6/.693:.4g}k
CA20 M1 0 1n
SA20 AN_ON 0 M1 0 SWA
"""
    if av == "masa": x += "SFM INV_IN MF FA 0 SWF\nRFM MF 0 0.05\n"
    elif av == "vaout": x += "SFM INV_IN MF FA 0 SWF\nDFM MF 0 DSB\n.model DSB D(Is=1.3e-6 N=1 Rs=0.15 Eg=0.69 Xti=2)\n"
    elif av.startswith("r"): x += f"SFM INV_IN MF FA 0 SWF\nRFM MF 0 {16.7 + float(av[1:])}\n"
    elif av == "p33": x += f"BFP P33 0 I = v(FA)*max(0, min(8, (v(P33)-{p33})*50))\n"
    r(".options reltol", x + ".options reltol")
    a = t.index("wrdata "); b = t.index("\n", a); t = t[:a] + f"wrdata w_{n}.txt v(VBAT) v(PWR_EN) v(P33) v(VSYS) v(VANA) v(INVS) v(INV_IN) v(IMON) v(IMF) v(AN_ON) v(ILIM) v(FA)" + t[b:]
    a = t.index(".save v(VBAT)"); b = t.index("\n", a); t = t[:a] + ".save v(VBAT) v(PWR_EN) v(P33) v(VSYS) v(VANA) v(INVS) v(INV_IN) v(IMON) v(IMF) v(AN_ON) v(ILIM) v(FA)" + t[b:]
    open(f, "w", encoding="latin1").write(t); return f
if __name__ == "__main__":
    PEG = "0 0 5m 0 5.001m 1"; L = []
    L += [w("sano"), w("sano_i25", i=.029), w("sano_i25_4.4", i=.029, vb=4.4), w("sano_i25_5.8", i=.029, vb=5.8), w("sano_i25_rapido", i=.029, ck=.75, vth=.396, eg=1.01, vos=5e-4), w("sano_i25_lim250", i=.029, lim=.25), w("sano_pegado", i=.029, btn=PEG)]
    for lim in (.25, .41, .62):
        for a in ("masa", "vaout", "r0", "r47"): L += [w(f"{a}_{int(lim*1000)}", a, lim=lim), w(f"{a}_previo_{int(lim*1000)}", a, lim=lim, previo=True)]
    L += [w(f"{a}_i25_lento", a, i=.029, ck=1.25, vth=.404, eg=.99, vos=-5e-4) for a in ("masa", "vaout", "r0", "r47", "r68")] + [w(f"r47_previo_lento", "r47", previo=True, ck=1.25, vth=.404, eg=.99, vos=-5e-4)]
    L += [w(f"masa_{vb}", "masa", vb=vb, lim=.62) for vb in (4.4, 5.8)] + [w("r47_pegado", "r47", btn=PEG), w("masa_pegado", "masa", btn=PEG), w("masa_previo_pegado", "masa", btn=PEG, previo=True)]
    for a in ("abierto", "corto"): L += [w(f"d23_{a}_r0", "r0", d23=a), w(f"d24_{a}_r0", "r0", d24=a, fin=200e-3), w(f"d23_{a}_sano", d23=a), w(f"d24_{a}_sano", d24=a)]
    L += [w("salida_abierta_r0", "r0", sal=False), w("ina_muerto_r0", "r0", ina=False)]
    L += [w(f"p33_{v}", "p33", p33=v) for v in (0, 2.0, 2.6, 2.8)] + [w("p33_2.6_sin_canalA", "p33", p33=2.6, canalA=False)]
    # justo por encima del umbral y con U3/U20 cuatro veces mas lentos: el pulso de ILIM_N debe durar lo bastante para que U3 enclave
    L += [w(f"justo_{i}_k{k}_c{c}", "r1e6", i=i/1e3, k=k, k18=k, ck=c, previo=True) for i in (41, 43) for k in (1, 4) for c in (.75, 1.25)] + [w(f"r47_k4_c{c}", "r47", k=4, k18=4, ck=c) for c in (.75, 1.25)]
    L += [w("winb_abierta_r47", "r47", d18="", d19="")]
    print(" ".join(L))
