"""Enclavado REAL de U18 en la v0.83, sin memoria ideal: modelo de pilas, U3, U17, U14, U5 y SW4 (casos_v081.py) mas U6, U18 con OUTB en WINB, D18 y D19.
PWIN lleva 1 nF. 'pulso' = exceso breve impuesto en +2,5 V. Uso: python casos_v083_corte.py ; python lanza.py 12 *.cir ; python analiza_v083_corte.py *.txt"""
import re
from casos_v081 import cir

def c(n, u6="0", pulso=None, d18="D18 AN_ON WINB DX", d19="D19 PWR_EN WINB DX", k18=1, cp="1n", winb="", r171="57.6k", **k):
    x = f"""BU6 VPOS_IN AVDD I = max(0, min(0.4, min((2.5*min(1,max(0,(v(VANA)-1.5)*2))-v(AVDD))*5, (v(VPOS_IN)-v(AVDD))/0.4)))
SU6 VPOS_IN AVDD FU6 0 SWU6
.model SWU6 SW(Ron=0.3 Roff=1e9 Vt=0.5 Vh=0.05)
BFU6 FU6 0 V = {u6}
DU6 AVDD VPOS_IN DB
CAV AVDD 0 30u
RAV AVDD 0 2.2k
BAV AVDD 0 I = 10m*min(1,max(0,v(AVDD)))
{'BPUL 0 AVDD I = max(-5,min(5,(v(PUL)-v(AVDD))*20))*(v(PUL) > 0.1 ? 1 : 0)' if pulso else ''}
{'VPUL PUL 0 PWL(' + pulso + ')' if pulso else ''}
R171 AVDD PWIN {r171}
R172 PWIN 0 10k
C108 PWIN 0 {cp}
SOU CU0 0 PWIN 0 SCB
RCU V1 CU0 10k
BU1 U1 0 V = (v(CU0) < 0.5 && v(VSYS) > 1.5) ? 1 : 0
RU1 U1 U2 {18e-6*k18*1e6/.693:.4g}k
CU2 U2 0 1n
SOU2 WINB 0 U2 0 SWA
.model DX D(Is=2.5n N=1.75 Rs=0.6)
{d18}
{d19}
{winb}
.save v(AVDD) v(WINB)"""
    k = {"vb": "PWL(0 0 10u 5)", "fin": 50e-3, "paso": "2u", "btn": "0 0 5m 0 5.001m 1", "c97": "10n", "cin": 14, "ta": 25e-3, **k}
    f = cir(n, extra=x, **k); t = open(f, encoding="latin1").read(); t = t.replace("v(HH) > 0.5 ? max(-20,", "v(HH) > 0.5 ? max(0,")   # al rearmar, U5 no devuelve carga a VSYS
    t = t.replace("v(AN_ON)\n.endc", "v(AN_ON) v(AVDD) v(WINB)\n.endc"); open(f, "w", encoding="latin1").write(t); return f

if __name__ == "__main__":
    F = "v(FA)"; L = []; SUEL = "0 0 5m 0 5.001m 1 8m 1 8.001m 0"
    for vb in (4.4, 5.8, 6.6):
        v = f"PWL(0 0 10u {vb})"; L += [c(f"E_u6_{vb}_pegado", F, vb=v), c(f"E_u6_{vb}_suelto", F, vb=v, btn=SUEL), c(f"E_u6_{vb}_x4", F, vb=v, k18=4), c(f"E_sano_{vb}", vb=v)]
    frio = dict(d18="D18 AN_ON WINB DF\n.model DF D(Is=1.77e-10 N=1.75 Rs=0.6)", d19="D19 PWR_EN WINB DF")   # VF +0,12 V: frio o pieza mala
    L += [c("E_u6_5.8_vf120mV", F, vb="PWL(0 0 10u 5.8)", **frio), c("E_u6_6.6_vf120mV", F, vb="PWL(0 0 10u 6.6)", **frio), c("E_u6_previo", "1"), c("E_u6_poca_carga", F, iload=.03), c("E_u6_mucha_carga", F, iload=.4)]
    for q in (2.65, 2.75, 2.85):
        for us in (1, 20, 100, 500): L.append(c(f"P_{q}_{us}us", pulso=f"0 0 25m 0 25.0001m {q} {25+us/1e3}m {q} {25.0001+us/1e3}m 0"))
    L += [c("P_2.85_100us_suelto", pulso="0 0 25m 0 25.0001m 2.85 25.1m 2.85 25.1001m 0", btn=SUEL), c("P_2.85_500us_suelto", pulso="0 0 25m 0 25.0001m 2.85 25.5m 2.85 25.5001m 0", btn=SUEL)]
    X = {"d18_abierto": dict(d18=""), "d18_corto": dict(d18="RD18 AN_ON WINB 0.1"), "d19_abierto": dict(d19=""), "d19_corto": dict(d19="RD19 PWR_EN WINB 0.1"), "winb_masa": dict(winb="RWG WINB 0 0.1"), "winb_abierto": dict(d18="", d19=""), "r171_abierta": dict(r171="1e9")}
    X |= {"d17_corto": dict(winb="RD17 AN_ON 0 0.1")}   # NWIN a 0 V: OUTA sujeta AN_ON
    for a, z in X.items(): L += [c(f"X_{a}_sano", **z), c(f"X_{a}_u6", F, **z)]
    print(" ".join(L))
