"""Bloqueo de carga v0.5: barrido de la tension en el USB de carga (V(VB)). V_ISO sigue a VB solo si F2 y PS1 funcionan
(PS1 entrega 5 V desde 4,5 V de entrada). Transistores y optoacoplador genericos; CTR minimo 100 % a 1 mA y la mitad a 0,1 mA."""
base = """bloqueo {n}
.model QN NPN(Is=6.7e-15 Bf={bf} Vaf=74 Rb=10 Rc=1)
.model DL D(Is=1e-14 N=1.75 Rs=5)
VS SWON 0 4.4
R91 SWON PWR 100k
R14 PWR 0 1meg
VE ANEN 0 3.3
R96 ANEN ANON 1k
VI VB 0 DC 0
R100 VB OA 2.2k
{opto}
BI VISO 0 V = {viso}
R92 VISO B1 10k
R93 B1 0 10k
R94 VISO B2 10k
R95 B2 0 10k
{q4}
{q5}
.temp {t}
.control
dc VI 0 5.5 0.005
wrdata {n}.txt v(PWR) v(ANON)
.endc
.end
"""
OP = "DLED OA LK DL\nVLED LK 0 0\nBOP PWR 0 I = {c}*max(0,i(VLED))*min(1,max(0,i(VLED))/1m+0.5)*tanh(max(0,v(PWR))/0.1)"
Q4, Q5, OK = "Q4 PWR B1 0 QN", "Q5 ANON B2 0 QN", "v(VB) > 4.5 ? 5 : 0"
N = dict(t=25, bf=150, q4=Q4, q5=Q5, opto=OP.format(c=1), viso=OK)
c = {"t0": {**N, "t": 0, "bf": 60, "opto": OP.format(c=.7)}, "t25": N, "t50": {**N, "t": 50, "bf": 300, "opto": OP.format(c=.7)},
     "F2_o_PS1_averiado": {**N, "viso": "0"}, "opto_averiado": {**N, "opto": "ROA OA 0 1e9"}, "opto_y_Q4_averiados": {**N, "opto": "ROA OA 0 1e9", "q4": ""},
     "opto_en_corto": {**N, "opto": "ROC PWR 0 10"}}
if __name__ == "__main__":
    for n, k in c.items():
        open(n + ".cir", "w").write(base.format(n=n, **k))
    print(" ".join(n + ".cir" for n in c))
