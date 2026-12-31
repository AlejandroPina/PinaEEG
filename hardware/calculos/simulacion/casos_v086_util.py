"""Util de averia para B4/B7a, v0.86, segunda version: cupon SIN U11 ni U14. Sustituye a la primera, que no tenia parada, ni bornes parasitos, y usaba 60 uF en AVSS.
F1: 3,96 V con limite de corriente y 10 uF propios -> K1 -> VANA (C73) -> R73 -> INV_IN (C74). F2: -3,75 V por 12 ohm -> KN -> VNEG (C76). KX conecta RX entre INV_IN y VNEG.
KN y KX son un solo conmutador (no se solapan ni con el mando averiado). Rele de seguridad: al soltarse abre K1, el conmutador queda en reposo y KD descarga VANA, INV_IN y VNEG a masa por 47 ohm.
Variantes: u12=True lleva un TPS72325 encendido (EN alto) con su salida en AVSS (C79 = 14 uF efectivos, R77 = 2,2k, 5 mA); u12=False lo deja sin montar y mete 7 uA en su lugar.
rebote: KX abre y cierra tres veces. ESR 5 mohm y ESL 1 nH por condensador; cableado de RX lx. Uso: python casos_v086_util.py ; python lanza.py 12 z_u_*.cir ; python analiza_v086_util.py z_u_*.txt"""
TN = 5e-3
def pwl(p): return "PWL(" + " ".join(f"{a:.9g} {b}" for a, b in p) + ")"
def u(n, rx=1, lim=.62, vto=1.1, temp=27, d20=True, d21=True, q9="si", u12=True, previo=False, muerto=1e-3, rebote=False, lx=100e-9, para=None, fin=30e-3, fuga=5, paso="1u", solape=False):
    e = 1e-7; tx = 1e-9 if previo else TN + muerto; px = [(0, 0), (tx, 0), (tx + e, 1)]
    if rebote:
        px = [(0, 0)]
        for a, b in ((0, 60e-6), (120e-6, 300e-6), (500e-6, None)):
            px += [(tx + a, 0), (tx + a + e, 1)] + ([(tx + b, 1), (tx + b + e, 0)] if b else [])
    pn = [(0, 0), (1e-3, 0)] if previo else [(0, 1), (TN, 1), (TN + e, 0)]
    if solape: pn = [(0, 1), (1, 1)]
    tp = para or 1; ps = [(0, 1), (tp, 1), (tp + e, 0)]
    cap = lambda a, nodo, v: f"L{a} {nodo} {a}B 1n\nR{a}E {a}B {a}A 5m\nC{a} {a}A 0 {v}"
    q = {"si": f"MQ9 NEG 0 NQ NQ AO34 W=1 L=1\nCDSQ NEG NQ 25p\nDQ9 NQ NEG DB\nBQL NEG NQ I = {fuga}u*tanh(v(NEG,NQ)/0.05)", "corto": "RQ9 NQ NEG 0.03"}[q9]
    reg = f"""BUV UV 0 V = v(NIN) < -2 ? 1 : 0
RUV UV EN1 1k
CUV EN1 0 1u
BU12 NIN AVSS I = -(v(EN1) > 0.02 ? 1 : 0)*max(0, min(0.3, min((v(AVSS)+2.5*v(EN1))*5, (v(AVSS)-v(NIN))/1.4)))
BCAR 0 AVSS I = 5m*max(0, min(1, -v(AVSS)))""" if u12 else ""
    t = f"""z_u_{n}
.model AO34 NMOS(Level=1 Vto={vto} Kp=20 Rd=0.02 Cgso=580p Cgdo=50p Is=1e-30)
.model DB D(Is=1e-14 N=1 Rs=0.5)
.model DS D(Is=5e-7 N=1.02 Rs=0.3 Cjo=10p Eg=0.69 Xti=2)
.model DSB D(Is=1.3e-6 N=1 Rs=0.05 Eg=0.69 Xti=2)
.model SWK SW(Ron=0.05 Roff=1e9 Vt=0.5 Vh=0.1)
VS VS 0 PWL(0 0 200u 3.96)
BS VS F1 I = max(0, min({lim}, (v(VS)-v(F1))/0.1))
RF1 F1 0 1meg
CF1P F1 0 100n
{cap('CF1', 'F1', '10u')}
S1 F1 VANA CS 0 SWK
{cap('C73', 'VANA', '0.9u')}
R73 VANA VINV 4.7
{cap('C74', 'VINV', '14u')}
SX VINV XA CX2 0 SWK
BX2 CX2 0 V = v(CX)*v(CS)
VCX CX 0 {pwl(px)}
LX XA XB {lx}
RLX XA XB 100
RX XB NEG {max(rx, 1e-3)}
VN VN 0 -3.75
RN VN NA 12
SN NA NEG CN2 0 SWK
BN2 CN2 0 V = v(CN)*v(CS)
VCN CN 0 {pwl(pn)}
VCS CS 0 {pwl(ps)}
BKD KD 0 V = 1 - v(CS)
SD1 VANA D1 KD 0 SWK
RD1 D1 0 47
SD2 NEG D2 KD 0 SWK
RD2 D2 0 47
SD3 VINV D3 KD 0 SWK
RD3 D3 0 47
{cap('C76', 'NEG', '8u')}
{'DK1 NEG 0 DSB' if d20 else '* sin D20'}
{q}
R75 NQ NIN 4.7
{cap('C77', 'NIN', '1.5u')}
R176 NIN 0 2200
{'DK2 NIN 0 DS' if d21 else '* sin D21'}
IU12 0 NIN 7u
{reg}
D7 NIN AVSS DS
R77 AVSS 0 2200
{cap('C79', 'AVSS', '14u')}
DP6 AVSS 0 DS
IAV 0 AVSS 45u
.temp {temp}
.options reltol=1e-3 method=gear itl4=100
.tran {paso} {fin} 0 {paso} uic
.control
run
wrdata z_u_{n}.txt v(VANA) v(VINV) v(XB) v(NEG) v(NQ) v(NIN) v(AVSS)
.endc
.end
"""
    f = f"z_u_{n}.cir"; open(f, "w", encoding="latin1").write(t); return f
if __name__ == "__main__":
    # P_: permitidos por el procedimiento. X_: solo simulados (no se hacen en banco). F_: pasos finos para el pico
    L = [u(f"P_previo_rx0_{int(l*1000)}_{T}C", rx=0, lim=l, previo=True, temp=T) for l in (.25, .41, .62) for T in (0, 50)]
    L += [u(f"P_rx{r}_{int(l*1000)}", rx=r, lim=l) for r in (1, 4.7, 22) for l in (.25, .41, .62)]
    L += [u("P_rx1_0C_vto145", vto=1.45, temp=0), u("P_rx1_50C_vto065", vto=.65, temp=50), u("P_rx1_sinU12", u12=False), u("P_Q9corto_sinU12_0C", q9="corto", u12=False, previo=True, temp=0)]
    L += [u("P_parada_VNEG", para=12e-3), u("P_parada_antes", para=4e-3, muerto=1e-3), u("P_parada_previo_rx0", rx=0, previo=True, para=12e-3), u("P_parada_sinU12", u12=False, para=12e-3)]
    L += [u("X_rx1_sinD20", d20=False), u("X_rx1_sinD21_0C", d21=False, temp=0), u("X_solape", solape=True), u("X_Q9corto_conU12_0C", q9="corto", temp=0, rx=1)]
    G = dict(paso="20n", fin=8e-3)
    L += [u("F_rx1", **G), u("F_rx1_muerto10us", muerto=1e-5, **G), u("F_rx1_rebote", rebote=True, **G), u("F_rx1_lx10n", lx=10e-9, **G), u("F_rx1_lx1u", lx=1e-6, **G), u("F_X_rx0_caliente", rx=0, **G), u("F_X_Q9corto_conU12_0C", q9="corto", temp=0, **G)]
    print(" ".join(L))
