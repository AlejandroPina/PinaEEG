"""Corte automático de la alimentación de +-2,5 V. Modelo PROPIO con datos de fichas; provoca averías en marcha.

Un interruptor (TPS22918) alimenta el inversor y el +2,5 V. Dos TPS3700 vigilan cada tensión por arriba y por abajo:
  ENCENDIDO = AN_EN y (ninguna excesiva, con espera) y (ninguna escasa, o todavía arrancando).
La espera y el tiempo de arranque se acortan para simular menos; el caso "ligero" usa la espera real.
"""
import sys


def cir(n, averia="", vsys=3.7, fsw=80e3, rsw=4.0, i=8e-3, prot=True, td=30e-6, k=1.0, espera=5e-3, arranque=15e-3,
        ta=20e-3, fin=32e-3, paso=200, cni=1.5, cn=70, cp=36, rf=10, rfp=33, extra="", salto=0.0, vs2=None, ref=3.3, diodo=True, muerto=False, v0=2.5):
    T = 1 / fsw; r = rsw / 4
    sw = lambda a, b, c, x: f"S{x} {a} {b} {c} 0 SW\n"
    A = lambda x: f"(time > {ta} ? 1 : 0)" if averia == x else "0"
    corto = f"SA {{}} {{}} FA 0 SWF\nVFA FA 0 PWL(0 0 {ta} 0 {ta+1e-6} 1)"
    fallo = {"neg_corto": corto.format("NIN", "AVSS"), "pos_corto": corto.format("VPI", "AVDD"), "inv_corto": corto.format("VINV", "NEG")}.get(averia, "")
    vb = f"PWL(0 0 100u {vsys} {ta} {vsys} {ta+20e-6} {vs2})" if vs2 is not None else f"PWL(0 0 100u {vsys})"
    # umbrales: divisor 82k5/3k24/14k7 desde AVDD; divisor 232k/21k5/226k desde 3,3 V filtrados hasta AVSS
    open(n + ".cir", "w", encoding="latin1").write(f"""{n}
.model SW SW(Ron={r} Roff=1e8 Vt=0.5 Vh=0.1)
.model SWF SW(Ron=0.3 Roff=1e9 Vt=0.5 Vh=0.1)
.model DS D(Is=2e-7 N=1.05 Rs=0.3 Cjo=10p)
.model DB D(Is=1e-14 N=1 Rs=0.5)
.model QN NPN(Is=1e-14 Bf=200 Cje=8p Cjc=3p)
.model QP PNP(Is=1e-14 Bf=200 Cje=8p Cjc=4p)
VB VB 0 {vb}
RB VB VSYS 0.1
CB VSYS 0 12u
VEN EN 0 PWL(0 0 0.5m 0 0.501m 3.3{f' {ta} 3.3 {ta+1e-6} 0' if averia == 'apagar' else ''})
* vigilantes
RP1 AVDD TPA 82.5k
RP2 TPA TPB 3.24k
RP3 TPB 0 14.7k
VREF REF 0 {ref}
RN1 REF TNA 232k
RN2 TNA TNB 21.5k
RN3 TNB AVSS 226k
BX XA 0 V = (v(TPB) > {0.4*k} ? 1 : 0) + (v(TNA) < {0.3945/k if k > 1 else 0.3945*(2-k)} ? 1 : 0) > 0.5 ? 1 : 0
BE EA 0 V = (v(TPA) < 0.3945 ? 1 : 0) + (v(TNB) > 0.4 ? 1 : 0) > 0.5 ? 1 : 0
RX XA XB 1k
CX XB 0 {td/0.693/1e3}
RE EA EB 1k
CE EB 0 {td/0.693/1e3}
* espera tras un exceso: baja en microsegundos, sube despacio
RH EN H 470k
CH H 0 {espera/0.86/470e3}
SH H 0 XB 0 SWH
.model SWH SW(Ron=100 Roff=1e9 Vt=0.5 Vh=0.05)
BON ON 0 V = {'(v(EN) > 1 ? 1 : 0)*(v(H) > 1.9 ? 1 : 0)*((v(EB) < 0.5 ? 1 : 0) + (time < %g ? 1 : 0) > 0.5 ? 1 : 0)' % arranque if prot else '(v(EN) > 1 ? 1 : 0)'}
* interruptor TPS22918: 580 us/V al subir, corte en unos 2 us, descarga 25+220 ohm
VSL SR 0 6
BSR 0 RA I = v(ON) > 0.5 ? (v(RA) < 5.5 ? 1.72e-6 : 0) : -min(1, max(0, v(RA)))*3e-3
CRA RA 0 1n
RRA RA 0 1e9
BSW VSYS VANA I = max(0, min(5, (min(v(RA), v(VSYS)) - v(VANA))/0.08))
DSW VANA VSYS DB
BQ VANA 0 I = v(ON) > 0.5 ? 0 : v(VANA)/245
CVA VANA 0 1u
* inversor
VP P 0 PULSE(0 1 0 50n 50n {T/2-150e-9} {T})
VM Q 0 PULSE(0 1 {T/2} 50n 50n {T/2-150e-9} {T})
RUV VINV UV 1k
CUV UV 0 5n
SUV R1V IK UV 0 SWU
.model SWU SW(Ron=1 Roff=1e8 Vt=1.7 Vh=0.1)
VR1 R1V 0 1
RIK IK 0 10k
CIK IK 0 1n
BIN IOK 0 V = (v(IK) > 0.5 ? 1 : 0)*(1 - {A('inv_para')})
BP PA 0 V = v(P)*v(IOK)
BQQ QA 0 V = v(Q)*v(IOK)
RIN VANA VINV 4.7
CIN VINV CI1 5u
RCI CI1 0 5m
{sw('VINV','CP','PA',1)}{sw('CM','0','PA',2)}{sw('CP','0','QA',3)}{sw('CM','NEG','QA',4)}CF CP CF1 5u
RCF CF1 CM 5m
CO NEG CO1 5u
RCO CO1 0 5m
DNEG NEG 0 DB
RF NEG NIN {rf}
CNI NIN CN1 {cni}u
RNI CN1 0 5m
* reguladores
RUN NIN UN 1k
CUN UN 0 5n
BE1 E1 0 V = v(UN) < -2 ? 1 : 0
RE1 E1 EN1 1k
CE1 EN1 0 0.2u
RB1 0 B1 100k
Q1 C1 B1 AVSS QN
RB2 B2 C1 47k
RBE VANA B2 100k
Q2 PE B2 VANA QP
RPD PE 0 100k
CPE PE 0 10n
BE2 E2 0 V = v(PE) > 1.0 ? 1 : 0
RE2 E2 EN2 1k
CE2 EN2 0 0.2u
BN NIN AVSS I = -(1 - {'1' if muerto else A('neg_abierto')})*(v(EN1) > 0.02 ? 1 : 0)*max(0, min(0.3, min((v(AVSS)+{v0}*v(EN1))*5, (v(AVSS)-v(NIN))/1.4)))
BPO VPI AVDD I = (v(EN2) > 0.02 ? 1 : 0)*max(0, min(0.36, min(({v0}*v(EN2)-v(AVDD))*5, (v(VPI)-v(AVDD))/0.47)))
RFP VANA VPI {rfp}
CPI VPI CP1 {cni}u
RPI CP1 0 5m
DRN NIN AVSS DB
DRP AVDD VPI DB
CN AVSS 0 {cn}u
CPP AVDD 0 {cp}u
RBN AVSS 0 2.2k
RBP AVDD 0 2.2k
{'DCL AVSS 0 DS' if diodo else ''}
{fallo}
{extra}
BL AVDD AVSS I = {i}*max(0,min(1,(v(AVDD)-v(AVSS))/2)) + {salto}*(time > {ta} ? (time < {ta+2e-3} ? 1 : 0) : 0)
.options reltol=1e-3 method=gear itl4=100
.save v(NIN) v(AVSS) v(AVDD) v(VANA) v(ON) v(VPI)
.tran 200n {fin} 0 {paso}n uic
.control
run
wrdata {n}.txt v(NIN) v(AVSS) v(AVDD) v(VANA) v(ON) v(VPI)
.endc
.end
"""); return n + ".cir"


if __name__ == "__main__":
    AV = ("neg_corto", "pos_corto", "neg_abierto", "inv_para", "inv_corto", "apagar")
    L = [cir("normal"), cir("normal_315", vsys=3.15, fsw=40e3, rsw=8.0), cir("salto_10mA", salto=10e-3)]
    L += [cir("usb_sube", vsys=3.15, vs2=4.4), cir("usb_baja", vsys=4.4, vs2=3.15)]
    L += [cir(a, a, vsys=4.4) for a in AV] + [cir("sin_" + a, a, vsys=4.4, prot=False) for a in AV[:5]]
    L += [cir(a + "_peor", a, vsys=4.4, td=60e-6, k=1.012, ref=3.366, v0=2.54) for a in ("neg_corto", "pos_corto")]
    L += [cir("neg_muerto_inicio", vsys=4.4, muerto=True), cir("neg_corto_inicio", "neg_corto", vsys=4.4, ta=1e-6),
          cir("bateria_fuera", vs2=0.0)]
    L += [cir("ligero", "neg_corto", vsys=4.4, i=0.2e-3, espera=40e-3, arranque=70e-3, ta=80e-3, fin=150e-3)]
    L += [cir("neg_corto_fino", "neg_corto", vsys=4.4, paso=50), cir("pos_corto_fino", "pos_corto", vsys=4.4, paso=50)]
    L += [cir("neg_corto_v1", "neg_corto", vsys=4.4, cn=20, cp=10, rf=4.7, rfp=10), cir("pos_corto_v1", "pos_corto", vsys=4.4, cn=20, cp=10, rf=4.7, rfp=10)]
    # tolerancias en contra del disparo falso: salidas al +2 %, vigilante al -1,5 % y 3,3 V al -2 %, con salto de carga
    L += [cir("falso_alto", v0=2.54, k=0.985, ref=3.234, salto=10e-3), cir("falso_bajo", vsys=3.15, fsw=40e3, rsw=8.0, v0=2.46, ref=3.366, salto=10e-3)]
    print(" ".join(L))
