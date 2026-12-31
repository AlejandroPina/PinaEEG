"""Util de averia para B4/B7a, v0.86: cupon SIN U11 ni U14. Fuente de 3,96 V con limite de corriente -> R73 -> INV_IN; resistencia RX entre INV_IN y VNEG; D20, C76, Q9, R75, D21, R176, C77 reales.
VNEG arranca a -3,75 V desde una segunda fuente por 12 ohm; SN la suelta a los 5 ms y SX conecta RX tras un tiempo muerto. "previo": RX puesta antes de dar tension.
Cargas del resto (D7, R77, fuga hacia AVSS) como en fuga_v086.py; U12 = 7 uA. Uso: python casos_v086_util.py ; python lanza.py 12 z_u_*.cir ; python analiza_v086_util.py z_u_*.txt"""
def u(n, rx=.1, muerto=1e-3, lim=.62, vto=1.1, temp=27, d20=True, d21=True, q9=True, previo=False, fin=30e-3, fuga=5):
    tn = 5e-3; tx = 1e-9 if previo else tn + muerto; q = f"MQ9 NEG 0 NQ NQ AO34 W=1 L=1\nCDSQ NEG NQ 25p\nDQ9 NQ NEG DB\nBQL NEG NQ I = {fuga}u*tanh(v(NEG,NQ)/0.05)" if q9 else "RQ9 NQ NEG 0.03"
    t = f"""z_u_{n}
.model AO34 NMOS(Level=1 Vto={vto} Kp=20 Rd=0.02 Cgso=580p Cgdo=50p Is=1e-30)
.model DB D(Is=1e-14 N=1 Rs=0.5)
.model DS D(Is=5e-7 N=1.02 Rs=0.3 Cjo=10p Eg=0.69 Xti=2)
.model DSB D(Is=1.3e-6 N=1 Rs=0.05 Eg=0.69 Xti=2)
.model SWK SW(Ron=0.05 Roff=1e9 Vt=0.5 Vh=0.1)
VS VS 0 PWL(0 0 200u 3.96)
BS VS VANA I = max(0, min({lim}, (v(VS)-v(VANA))/0.1))
CVA VANA 0 10u
R73 VANA VINV 4.7
C74 VINV 0 14u
SX VINV XA CX 0 SWK
VCX CX 0 PWL(0 0 {tx} 0 {tx+1e-6} 1)
RX XA NEG {rx}
VN VN 0 -3.75
RN VN NA 12
SN NA NEG CN 0 SWK
VCN CN 0 {0 if previo else f'PWL(0 1 {tn} 1 {tn+1e-6} 0)'}
C76 NEG 0 8u
{'DK1 NEG 0 DSB' if d20 else '* sin D20'}
{q}
R75 NQ NIN 4.7
C77 NIN 0 1.5u
R176 NIN 0 2200
{'DK2 NIN 0 DS' if d21 else '* sin D21'}
IU12 0 NIN 7u
D7 NIN AVSS DS
R77 AVSS 0 2200
CAV AVSS 0 60u
IAV 0 AVSS 45u
.temp {temp}
.options reltol=1e-3 method=gear itl4=100
.tran 1u {fin} 0 1u uic
.control
run
wrdata z_u_{n}.txt v(VANA) v(VINV) v(XA) v(NEG) v(NQ) v(NIN) v(AVSS)
.endc
.end
"""
    f = f"z_u_{n}.cir"; open(f, "w", encoding="latin1").write(t); return f
if __name__ == "__main__":
    L = [u(f"rx{r}_lim{int(l*1000)}", rx=r, lim=l) for r in (.1, 1, 4.7, 22, 100) for l in (.25, .62)]
    L += [u(f"muerto{int(m*1e6)}us", muerto=m) for m in (-1e-4, 0, 1e-5, 1e-2)] + [u(f"previo_{T}C", previo=True, temp=T) for T in (0, 50)]
    L += [u("vto065_50C", vto=.65, temp=50), u("vto145_0C", vto=1.45, temp=0), u("sinD20", d20=False), u("sinD21_0C", d21=False, temp=0), u("sinD20_vto065_50C", d20=False, vto=.65, temp=50), u("q9corto_0C", q9=False, temp=0)]
    print(" ".join(L))
