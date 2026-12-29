"""Alimentación de +-2,5 V sin corte automático. Modelo PROPIO con datos de fichas, no modelos de TI.

VSYS -> 4,7 ohm -> LM2664 (lo enciende AN_EN) -> filtro -> TPS72325 -> AVSS; VSYS -> 10 ohm -> TPS73225 -> AVDD,
habilitado por AN_EN solo si ya hay tension negativa; VSYS -> TPS7A2030 -> DVDD 3,0 V, habilitado desde AVDD.
El evento o la avería ocurre en ta.
"""


def cir(n, ev="", vsys=3.7, fsw=80e3, rsw=4.0, rex=0.0, i=10e-3, ta=15e-3, fin=40e-3, paso=200, cn=30, cp=15, rf=4.7, rfp=10,
        rb=2.2e3, vs2=None, salto=0.0, en=None, sch=True, dsch=True, vn=2.5, vp=2.5):
    T = 1 / fsw; r = rsw / 4
    sw = lambda a, b, c, x: f"S{x} {a} {b} {c} 0 SW\n"
    A = lambda x: f"(time > {ta} ? 1 : 0)" if ev == x else "0"
    c0 = f"SA {{}} {{}} FA 0 SWF\nVFA FA 0 PWL(0 0 {ta} 0 {ta+1e-6} 1)"
    fallo = {"neg_corto": c0.format("NIN", "AVSS"), "pos_corto": c0.format("VPI", "AVDD"), "inv_corto": c0.format("VINV", "NEG"),
             "dig_corto": c0.format("VANA", "DVDD"), "npn_corto": "RNC C1 AVSS 1", "pnp_corto": "RPC PE VANA 1"}.get(ev, "")
    vb = f"PWL(0 0 100u {vsys} {ta} {vsys} {ta+20e-6} {vs2})" if vs2 is not None else f"PWL(0 0 100u {vsys})"
    ven = "0 0 0.5m 0 0.501m 3.3 " + (en or (f"{ta} 3.3 {ta+1e-6} 0" if ev == "apagar" else ""))
    muerto = ev == "neg_muerto"
    open(n + ".cir", "w", encoding="latin1").write(f"""{n}
.model SW SW(Ron={r} Roff=1e8 Vt=0.5 Vh=0.1)
.model SWF SW(Ron=0.3 Roff=1e9 Vt=0.5 Vh=0.1)
.model SWB SW(Ron=0.1 Roff=1e9 Vt=0.5 Vh=0.1)
.model DS D(Is=2e-7 N=1.05 Rs=0.3 Cjo=10p)
.model DB D(Is=1e-14 N=1 Rs=0.5)
.model QN NPN(Is=1e-14 Bf=200 Cje=8p Cjc=3p)
.model QP PNP(Is=1e-14 Bf=200 Cje=8p Cjc=4p)
VB VB 0 {vb}
SB VB VSYS KB 0 SWB
VKB KB 0 PWL(0 1 {ta} 1 {ta+1e-6} {0 if ev.startswith('bateria') else 1})
CB VSYS CB1 30u
RCB CB1 0 5m
* resto del equipo: 80 mA hasta que el convertidor de 3,3 V se para
BLS VSYS 0 I = 80m*max(0, min(1, (v(VSYS) - 1.8)*5))
VEN EN0 0 PWL({ven})
{'BEN EN 0 V = min(v(EN0), max(0, (v(VSYS)-1.8)*20))' if ev == 'bateria' else 'REN0 EN0 EN 1'}
* inversor; SD con 10k
BON ON 0 V = v(EN) > 1 ? 1 : 0
BSR 0 RA I = v(ON) > 0.5 ? (v(RA) < 5.5 ? 1.72e-6 : 0) : -min(1, max(0, v(RA)))*3e-3
CRA RA 0 1n
RRA RA 0 1e9
BSW VSYS VANA I = max(0, min(5, (min(v(RA), v(VSYS)) - v(VANA))/0.08))
DSW VANA VSYS DB
BQO VANA 0 I = v(ON) > 0.5 ? 0 : v(VANA)/245
CVA VANA CVX 1u
RCVA CVX 0 5m
RSD VINV SD 1k
CSD SD 0 5n
SIK VR1 IK SD 0 SWU
.model SWU SW(Ron=1 Roff=1e8 Vt=1.4 Vh=0.1)
VR1 VR1 0 1
RIK IK 0 10k
CIK IK 0 1n
BIN IOK 0 V = (v(IK) > 0.5 ? 1 : 0)*(1 - {A('inv_para')})
VP P 0 PULSE(0 1 0 50n 50n {T/2-150e-9} {T})
VQ Q 0 PULSE(0 1 {T/2} 50n 50n {T/2-150e-9} {T})
BP PA 0 V = v(P)*v(IOK)
BQ QA 0 V = v(Q)*v(IOK)
RIN VANA VINV 4.7
CIN VINV CI1 5u
RCI CI1 0 5m
{sw('VINV','CP','PA',1)}{sw('CM','0','PA',2)}{sw('CP','0','QA',3)}{sw('CM','NEG','QA',4)}CF CP CF1 5u
RCF CF1 CM 5m
CO NEG CO1 5u
RCO CO1 0 5m
DNEG NEG 0 DB
RF NEG NIN {rf+rex}
CNI NIN CN1 5u
RNI CN1 0 5m
* -2,5 V
RUN NIN UN 1k
CUN UN 0 5n
BE1 E1 0 V = (v(UN) < -2 ? 1 : 0)*(v(VANA) > 1.5 ? 1 : 0)
RE1 E1 EN1 1k
CE1 EN1 0 1u
BN NIN AVSS I = -(1 - {'1' if muerto else A('neg_abierto')})*(v(EN1) > 0.02 ? 1 : 0)*max(0, min(0.3, min((v(AVSS)+{vn}*v(EN1))*5, (v(AVSS)-v(NIN))/1.4)))
DRN NIN XRN DB
VRN XRN AVSS 0
{'DTI NIN AVSS DS' if dsch else ''}
* permiso del +2,5 V: NPN con emisor en AVSS y divisor 100k/56k (conduce hacia -1,8 V), PNP desde AN_EN, divisor 10k/22k hacia EN
RB1 0 B1 100k
RB3 B1 AVSS 56k
Q1 C1 B1 AVSS QN
RB2 B2 C1 47k
RBE VANA B2 100k
Q2 PE B2 VANA QP
REA PE EP 10k
REB EP 0 27k
CEP EP 0 1n
BE2 E2 0 V = (v(EP) > 1.2 ? 1 : 0)*(1 - {A('pos_abierto')})
RE2 E2 EN2 1k
CE2 EN2 0 0.6u
BPO VPI AVDD I = (v(EN2) > 0.02 ? 1 : 0)*max(0, min(0.4, min(({vp}*v(EN2)-v(AVDD))*5, (v(VPI)-v(AVDD))/0.4)))
DRP AVDD XRP DB
VRP XRP VPI 0
RFP VANA VPI {rfp}
CPI VPI CP1 5u
RPI CP1 0 5m
CN AVSS CNX {cn}u
RCN CNX 0 5m
CPP AVDD CPX {cp}u
RCP CPX 0 5m
RBN AVSS 0 {rb}
RBP AVDD 0 {rb}
{'DCL AVSS 0 DS' if sch else ''}
* 3,0 V digital; EN desde AVDD con divisor 10k/10k
BE3 E3 0 V = v(AVDD) > 1.6 ? 1 : 0
RE3 E3 EN3 1k
CE3 EN3 0 0.1u
BDV VANA DVDD I = (v(EN3) > 0.02 ? 1 : 0)*max(0, min(0.4, min((3.0*v(EN3)-v(DVDD))*5, (v(VANA)-v(DVDD))/0.6)))
DRD DVDD VANA DB
BDD DVDD 0 I = v(EN3) > 0.3 ? 0 : max(0, v(DVDD))/150
CDV DVDD CDX 4u
RDV CDX 0 5m
BLD DVDD 0 I = 2m*max(0, min(1, v(DVDD)/1.5))
{fallo}
BL AVDD AVSS I = {i}*max(0,min(1,(v(AVDD)-v(AVSS))/2)) + {salto}*(time > {ta} ? (time < {ta+2e-3} ? 1 : 0) : 0)
.options reltol=1e-3 method=gear itl4=100
.save v(NIN) v(AVSS) v(AVDD) v(DVDD) v(VSYS) v(VPI) i(VRN) i(VRP) i(VB)
.tran 200n {fin} 0 {paso}n uic
.control
run
wrdata {n}.txt v(NIN) v(AVSS) v(AVDD) v(DVDD) v(VSYS) v(VPI) i(VRN) i(VRP) i(VB)
.endc
.end
"""); return n + ".cir"


PEOR = dict(fsw=40e3, rsw=8.0, rex=5.0)
if __name__ == "__main__":
    L = [cir("n370"), cir("n330_peor", vsys=3.3, salto=10e-3, **PEOR), cir("n315_peor", vsys=3.15, salto=10e-3, **PEOR), cir("n440", vsys=4.4)]
    L += [cir("n370_fino", paso=50), cir("n315_fino", vsys=3.15, salto=10e-3, paso=50, **PEOR)]
    L += [cir("b3819", vsys=3.819), cir("b3819_peor", vsys=3.819, salto=10e-3, **PEOR), cir("n340_peor", vsys=3.4, salto=10e-3, **PEOR)]
    L += [cir("usb_sube", vsys=3.15, vs2=4.4), cir("usb_baja", vsys=4.4, vs2=3.15)]
    L += [cir("apagar", "apagar", fin=60e-3), cir("apagar_ligero", "apagar", i=0.2e-3, fin=90e-3), cir("bateria", "bateria", fin=60e-3),
          cir("bateria_en_alto", "bateria_en", fin=60e-3), cir("bateria_sin_diodo", "bateria", dsch=False, fin=60e-3)]
    L += [cir(f"rearme_{m}ms", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(30+m)*1e-3) for m in (1, 5, 15, 50)]
    L += [cir(a, a, vsys=4.4) for a in ("neg_corto", "pos_corto", "neg_abierto", "pos_abierto", "inv_para", "inv_corto", "dig_corto", "neg_muerto", "npn_corto", "pnp_corto")]
    L += [cir("neg_corto_45", "neg_corto", vsys=4.5)]
    print(" ".join(L))
