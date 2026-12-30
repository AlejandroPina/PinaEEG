"""Alimentación de +-2,5 V sin corte automático. Modelo PROPIO con datos de fichas, no modelos de TI.

VSYS -> 4,7 ohm -> LM2664  -> filtro -> TPS72325 -> AVSS; VSYS -> 10 ohm -> TPS73225 -> AVDD,
habilitado solo si ya hay tension negativa; VSYS -> TPS7A2030 -> DVDD 3,0 V, habilitado desde AVDD.
El evento o la avería ocurre en ta.
"""


def cir(n, ev="", vsys=3.7, fsw=80e3, rsw=4.0, rex=0.0, i=10e-3, ta=15e-3, fin=40e-3, paso=200, cn=36, cp=18, ce=8, rf=4.7, rfp=10,
        rb=2.2e3, vs2=None, salto=0.0, en=None, sch=True, dsch=True, vn=2.5, vp=2.5, cap=3.0, ref=True, dpos=True, den=False, rq=2200,
        clamp=True, vtc=1.0, tc="100n", bfc=150, e2=0.6, e1=1.0):
    T = 1 / fsw; r = rsw / 4
    sw = lambda a, b, c, x: f"S{x} {a} {b} {c} 0 SW\n"
    A = lambda x: f"(time > {ta} ? 1 : 0)" if ev == x else "0"
    c0 = f"SA {{}} {{}} FA 0 SWF\nVFA FA 0 PWL(0 0 {ta} 0 {ta+1e-6} 1)"
    fallo = {"neg_corto": c0.format("NIN", "AVSS"), "pos_corto": c0.format("VPI", "AVDD"), "inv_corto": c0.format("VINV", "NEG"),
             "dig_corto": c0.format("VANA", "DVDD"), "npn_corto": "RNC C1 AVSS 1", "pnp_corto": "RPC PE VANA 1",
             "q7_corto": "SQ7 AVDD 0 FA 0 SWF\nVFA FA 0 1", "q8_corto": "RQ8 GCL 0 1", "q8_abierto": "RQ8 BCL 0 1"}.get(ev, "")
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
* interruptor de entrada TPS22918 e inversor
BON ON 0 V = v(EN) > 1 ? 1 : 0
BSR 0 RA I = v(ON) > 0.5 ? (v(RA) < 5.5 ? 1.72e-6 : 0) : -min(1, max(0, v(RA)))*3e-3
CRA RA 0 1n
RRA RA 0 1e9
BSW VSYS VANA I = max(0, min(5, (min(v(RA), v(VSYS)) - v(VANA))/0.08))
DSW VANA VSYS DB
BQO VANA 0 I = v(ON) > 0.5 ? 0 : v(VANA)/{rq+25}
CVA VANA CVX 2u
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
CIN VINV CI1 {ce}u
RCI CI1 0 5m
{sw('VINV','CP','PA',1)}{sw('CM','0','PA',2)}{sw('CP','0','QA',3)}{sw('CM','NEG','QA',4)}CF CP CF1 {ce}u
RCF CF1 CM 5m
CO NEG CO1 {ce}u
RCO CO1 0 5m
DNEG NEG 0 DB
RF NEG NIN {rf+rex}
CNI NIN CN1 {ce}u
RNI CN1 0 5m
* -2,5 V
RUN NIN UN 1k
CUN UN 0 5n
BE1 E1 0 V = (v(UN) < -2 ? 1 : 0)*(v(VANA) > 1.5 ? 1 : 0)
RE1 E1 EN1 1k
CE1 EN1 0 {e1}u
BN NIN AVSS I = -(1 - {'1' if muerto else A('neg_abierto')})*(v(EN1) > 0.02 ? 1 : 0)*max(0, min(0.3, min((v(AVSS)+{vn}*v(EN1))*5, (v(AVSS)-v(NIN))/1.4)))
DRN NIN XRN DB
VRN XRN AVSS 0
{'DTI NIN AVSS DS' if dsch else ''}
* permiso del +2,5 V: NPN con emisor en AVSS y divisor 100k/56k (conduce hacia -1,8 V), PNP desde VANA, divisor 10k/27k hacia EN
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
CE2 EN2 0 {e2}u
* limite de U6 segun su salida (ficha TPS732, 6.3.2): 0 mA a -0,2 V. Lineal hasta 0,5 V
BPO VPI AVDD I = max(0, min(1, (v(AVDD)+0.2)/0.7))*(v(EN2) > 0.02 ? 1 : 0)*max(0, min(0.4, min(({vp}*v(EN2)-v(AVDD))*5, (v(VPI)-v(AVDD))/0.4)))
DRP AVDD XRP DB
VRP XRP VPI 0
{f"""* Q7 sujeta la salida de U6 a masa hasta despues del permiso; Q8 lo suelta con retardo (v0.7)
MCL AVDD GCL 0 0 MCLM W=1 L=1
.model MCLM NMOS(Level=1 Vto={vtc} Kp=20 Rd=0.02 Cgso=600p Cgdo=70p)
DMC 0 AVDD DB
RGC VANA GCL 100k
CGC GCL 0 1n
QCL GCL BCL 0 QCLM
.model QCLM NPN(Is=1e-14 Bf={bfc} Cje=8p Cjc=3p)
RCL1 PE XCL 47k
CCL XCL 0 {tc}
RCL2 XCL BCL 47k
RCL3 BCL 0 100k""" if clamp else ""}
RFP VANA VPI {rfp}
CPI VPI CP1 {ce}u
RPI CP1 0 5m
CN AVSS CNX {cn}u
RCN CNX 0 5m
CPP AVDD CPX {cp}u
RCP CPX 0 5m
RBN AVSS 0 {rb}
RBP AVDD 0 {rb}
{'DCL AVSS 0 DS' if sch else ''}
* 3,0 V digital; EN desde AVDD con divisor 10k/10k
BE3 E3 0 V = v(ENP) > 0.8 ? 1 : 0
RE3 E3 EN3 1k
CE3 EN3 0 0.1u
BDV VANA DVDD I = (v(EN3) > 0.02 ? 1 : 0)*max(0, min(0.4, min((3.0*v(EN3)-v(DVDD))*5, (v(VANA)-v(DVDD))/0.6)))
DRD DVDD VANA DB
DRS DVDD VANA DS
RBD DVDD 0 2.2k
BDD DVDD 0 I = v(EN3) > 0.3 ? 0 : max(0, v(DVDD))/150
CDV DVDD CDX 5u
RDV CDX 0 5m
BLD DVDD 0 I = 2m*max(0, min(1, v(DVDD)/1.5))
* condensadores entre AVDD y AVSS junto al ADS1299, y los de su referencia (hacia AVSS) con los diodos de sus patillas
CAA AVDD CAX {cap}u
RAA CAX AVSS 5m
{'''BRF VRF 0 V = v(AVSS) + min(4.5, max(0, v(AVDD)-v(AVSS)-0.1))
RRF VRF VREFP 100
CRF VREFP CRX 10u
RCR CRX AVSS 5m
DR1 VREFP AVDD DB
DR2 AVSS VREFP DB
BV1 VV1 0 V = v(AVSS) + min(1.2, max(0, v(AVDD)-v(AVSS)))
RV1 VV1 VCAP1 330
CV1 VCAP1 CVY 100u
RVY CVY AVSS 5m
DV1 VCAP1 AVDD DB
DV2 AVSS VCAP1 DB''' if ref else ''}
{'DPOS 0 AVDD DS' if dpos else ''}
* patilla EN del TPS7A2030, con su diodo hacia VANA
REN1 AVDD ENP 10k
REN2 ENP 0 10k
CEN3 ENP 0 100p
{'DEN ENP VANA DBAT' if den else ''}
.model DBAT D(Is=1.5e-7 N=1.03 Rs=2 Cjo=10p)
{fallo}
BL AVDD AVSS I = {i}*max(0,min(1,(v(AVDD)-v(AVSS))/2)) + {salto}*(time > {ta} ? (time < {ta+2e-3} ? 1 : 0) : 0)
.options reltol=1e-3 method=gear itl4=100
.save v(NIN) v(AVSS) v(AVDD) v(DVDD) v(VSYS) v(VPI) i(VRN) i(VRP) i(VB) v(VANA) v(ENP)
.tran 200n {fin} 0 {paso}n uic
.control
run
wrdata {n}.txt v(NIN) v(AVSS) v(AVDD) v(DVDD) v(VSYS) v(VPI) i(VRN) i(VRP) i(VB) v(VANA) v(ENP)
.endc
.end
"""); return n + ".cir"


PEOR = dict(fsw=40e3, rsw=8.0, rex=5.0)
if __name__ == "__main__":
    MIN = dict(cn=28, cp=20, ce=5)   # peor reparto y condensadores bajos
    NOM = dict(cn=44, cp=20, ce=10)  # sin perdida de capacidad
    ap = dict(ev="apagar", fin=45e-3)
    L = [cir("n370"), cir("n440", vsys=4.4), cir("n460", vsys=4.6, fin=20e-3), cir("apagar460", "apagar", vsys=4.6, fin=45e-3), cir("n370_fino", paso=50, fin=20e-3), cir("sin_Q7", clamp=False, fin=20e-3)]
    for v in (3.5, 4.2):  # Q7 y Q8 en sus extremos, arranques lentos y rapidos, condensadores al reves de lo deseado
        for j, k in enumerate((dict(vtc=.65, bfc=300, tc="80n"), dict(vtc=1.45, bfc=60, tc="120n"), dict(e1=3.0, e2=2.0), dict(e1=.2, e2=.1), dict(cp=12, cn=44, cap=5), dict(i=25e-3))):
            L.append(cir(f"q7_{int(v*10)}_{j}", vsys=v, fin=25e-3, ta=20e-3, **k))
    L += [cir(f"n{int(v*100)}_peor", vsys=v, salto=10e-3, fin=20e-3, **PEOR) for v in (3.15, 3.3, 3.4, 3.5, 3.6)]
    L += [cir("min_n340", vsys=3.4, salto=10e-3, fin=20e-3, **PEOR, **MIN), cir("nom_n340", vsys=3.4, salto=10e-3, fin=20e-3, **PEOR, **NOM)]
    for k, c in (("", {}), ("min_", MIN), ("nom_", NOM)):
        L += [cir(k + "apagar", **ap, **c), cir(k + "ligero", "apagar", i=0.2e-3, fin=60e-3, **c), cir(k + "bateria", "bateria", fin=45e-3, **c)]
    L += [cir("apagar315", vsys=3.15, **ap), cir("apagar440", vsys=4.4, **ap)]
    L += [cir("usb_sube", vsys=3.15, vs2=4.4), cir("usb_baja", vsys=4.4, vs2=3.15)]
    L += [cir(f"rearme_{m}ms", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(30+m)*1e-3) for m in (1, 5, 15, 50)]
    L += [cir(a, a, vsys=4.4, fin=30e-3) for a in ("neg_corto", "pos_corto", "neg_abierto", "pos_abierto", "inv_para", "inv_corto", "dig_corto", "neg_muerto", "npn_corto", "pnp_corto")]
    L += [cir(a, a, vsys=4.4, fin=20e-3) for a in ("q7_corto", "q8_corto", "q8_abierto")]  # averiados desde el principio
    print(" ".join(L))
