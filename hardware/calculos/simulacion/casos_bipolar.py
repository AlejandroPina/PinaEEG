"""Alimentación analógica de +-2,5 V para PinaEEG. Modelo PROPIO con datos de fichas (no son modelos de TI).

LM2664: cuatro interruptores (Rsw suma 4 a 8 ohm), fSW 40 a 80 kHz. Reguladores: elemento serie con caída y límite de
corriente; el rechazo al rizado (PSRR) NO está aquí: lo aplica analiza.py con la ficha.
"""
# El +2,5 V solo se habilita si hay tension negativa: NPN con emisor en AVSS y base a masa, que activa un PNP desde AN_EN
PERM = """.model QN NPN(Is=1e-14 Bf=200 Cje=8p Cjc=3p)
.model QP PNP(Is=1e-14 Bf=200 Cje=8p Cjc=4p)
RB1 0 B1 100k
Q1 C1 B1 AVSS QN
RB2 B2 C1 47k
RBE EN B2 100k
Q2 PE B2 EN QP
RPD PE 0 100k
CPE PE 0 10n"""


def cir(n, vsys, fsw=80e3, rsw=4.0, c=7.0, i=8e-3, di=0.0, rf=4.7, tp=1e-3, tn=20e-6, clamp=True, muerto=False, permiso=False, apaga=False, rin=0.001, paso=200):
    T = 1 / fsw; r = rsw / 4
    sw = lambda a, b, k, x: f"S{x} {a} {b} {k} 0 SW\n"
    open(n + ".cir", "w", encoding="latin1").write(f"""{n}
.model SW SW(Ron={r} Roff=1e8 Vt=0.5 Vh=0.1)
.model DS D(Is=2e-7 N=1.05 Rs=0.3 Cjo=10p)
.model DB D(Is=1e-14 N=1 Rs=0.5)
VB VB 0 PWL(0 0 100u {vsys})
RB VB VSYS 0.1
CB VSYS 0 12u
VEN EN 0 PWL(0 0 0.5m 0 0.501m 3.3{' 6m 3.3 6.001m 0' if apaga else ''})
{PERM if permiso else 'EPE PE 0 EN 0 1'}
VP P 0 PULSE(0 1 0 50n 50n {T/2-150e-9} {T})
VM Q 0 PULSE(0 1 {T/2} 50n 50n {T/2-150e-9} {T})
BP PA 0 V = v(P)*(v(EN) > 1.7 ? 1 : 0)
BQ QA 0 V = v(Q)*(v(EN) > 1.7 ? 1 : 0)
RIN VSYS VINV {rin}
CIN VINV 0 {c}u
{sw('VINV','CP','PA',1)}{sw('CM','0','PA',2)}{sw('CP','0','QA',3)}{sw('CM','NEG','QA',4)}CF CP CF1 {c}u
RCF CF1 CM 5m
CO NEG CO1 {c}u
RCO CO1 0 5m
DNEG NEG 0 DB
RF NEG NIN {rf}
CNI NIN CNI1 {c}u
RNI CNI1 0 5m
* retardos de los reguladores: {tn} s el negativo, {tp} s el positivo
BEN1 E1 0 V = v(EN) > 1.5 ? 1 : 0
RE1 E1 EN1 1k
CE1 EN1 0 {tn/1e3}
BE2 E2 0 V = v(PE) > 1.0 ? 1 : 0
RE2 E2 EN2 1k
CE2 EN2 0 {tp/1e3}
* objetivo con arranque suave
BTN TN 0 V = -2.5*v(EN1)
BTP TP 0 V = 2.5*v(EN2)
BN NIN AVSS I = -{0 if muerto else 1}*(v(EN1) > 0.02 ? 1 : 0)*max(0, min(0.3, min((v(AVSS)-v(TN))*5, (v(AVSS)-v(NIN))/1.4)))
BPO VPI AVDD I = (v(EN2) > 0.02 ? 1 : 0)*max(0, min(0.36, min((v(TP)-v(AVDD))*5, (v(VPI)-v(AVDD))/0.47)))
RFP VSYS VPI 2.2
CPI VPI 0 {c}u
DRN NIN AVSS DB
CN AVSS 0 {2.2*c}u
CPP AVDD 0 {2.2*c}u
{'DCL AVSS 0 DS' if clamp else ''}
* consumo del ADS1299 entre AVDD y AVSS
BL AVDD AVSS I = {i}*max(0,min(1,(v(AVDD)-v(AVSS))/2)) + {di}*(time > 8m ? (time < 10m ? 1 : 0) : 0)
.ic v(NEG)=0 v(NIN)=0 v(AVSS)=0 v(AVDD)=0
.options reltol=1e-3 method=gear itl4=100
.save v(NEG) v(NIN) v(AVSS) v(AVDD) v(VSYS) i(VB) v(EN)
.tran 100n 12m 0 {paso}n uic
.control
run
wrdata {n}.txt v(NEG) v(NIN) v(AVSS) v(AVDD) v(VSYS) i(VB)
.endc
.end
"""); return n + ".cir"
if __name__ == "__main__":
    L = [cir(f"v{int(v*100)}", v, di=10e-3) for v in (3.15, 3.3, 3.7, 4.4)]
    L += [cir("peor", 3.3, 40e3, 8.0, 5.0, di=10e-3), cir("peor315", 3.15, 40e3, 8.0, 5.0, di=10e-3), cir("peor44", 4.4, 40e3, 8.0, 5.0, di=10e-3)]
    L += [cir("vacio", 3.7, i=0.2e-3), cir("junto", 3.7, tp=20e-6), cir("junto_sin", 3.7, tp=20e-6, clamp=False), cir("orden_sin", 3.7, clamp=False), cir("invertido", 3.7, tp=20e-6, tn=1e-3)]
    L += [cir("averia_sin", 3.7, muerto=True, clamp=False, tp=20e-6), cir("averia_diodo", 3.7, muerto=True, tp=20e-6),
          cir("averia_perm", 3.7, muerto=True, permiso=True, tp=20e-6), cir("final", 3.7, permiso=True, tp=200e-6, di=10e-3),
          cir("final_peor", 3.15, 40e3, 8.0, 5.0, permiso=True, tp=200e-6, di=10e-3), cir("final_apaga", 3.7, permiso=True, tp=200e-6, apaga=True)]
    for r in (4.7, 10):
        L += [cir(f"rin{r}", 3.7, permiso=True, tp=200e-6, di=10e-3, rin=r), cir(f"rin{r}_44", 4.4, permiso=True, tp=200e-6, rin=r),
              cir(f"rin{r}_peor", 3.15, 40e3, 8.0, 5.0, permiso=True, tp=200e-6, di=10e-3, rin=r)]
    L += [cir("rin4.7_fino", 3.7, permiso=True, tp=200e-6, di=10e-3, rin=4.7, paso=50),
          cir("rin4.7_averia", 3.7, permiso=True, muerto=True, tp=200e-6, rin=4.7)]
    print(" ".join(L))
