"""Entrada de pilas, corte, U14 en corto y U4 averiado: v0.8 contra v0.81. Modelo PROPIO con datos de fichas, no de TI.

v0.8 : U4 y U14 cuelgan de VBAT; PWR_EN los habilita; C97 da el impulso al subir VBAT; EN de U4 entrega 0,7 + 1,4 uA (ficha, p. 6).
v0.81: U17 (TPS22810) alimenta a los dos (VPWR); el impulso lo da SW4 con C97 = 22 nF y C96 = 1 nF (con 100 y 10 nF reintentaba hasta 61 veces); U16 vigila +3V3; filtros en U7.
Tiempos de U3/U16: 18 us al bajar y 29 us al subir (tipicos, sin maximo en la ficha); U5/U17: 3,3 us. 'k' los multiplica.
Uso: python casos_v081.py   (escribe los .cir y su lista)
"""

def cir(n, v81=True, vb="PWL(0 0 10u 5)", rb=.3, rbt=None, iload=.12, fin=60e-3, paso="20u", btn="0 0", ev="", ta=20e-3, k=1.0, ip=2.1e-6, c96=None, c97=None,
        an="0 0 12m 0 12.01m 3.3", r14=.05, r4s=.076, u16=True, u3b=True, il=3, cvb=8, hst=0, csys=(9, 8), cin=8, extra=""):
    f = lambda x: 1 if ev == x else 0
    d = lambda t: f"{t*k*1e6/.693:.4g}"   # kohm con 1 nF: t = 0,693 RC
    v0 = not v81
    open(n + ".cir", "w", encoding="latin1").write(f"""{n}
.model SWA SW(Ron=60 Roff=1e9 Vt=0.5 Vh=0.05)
.model SWF SW(Ron=1m Roff=1e9 Vt=0.5 Vh=0.05)
.model DS1 D(Is=2.5n N=1.75 Rs=0.6)
.model DS D(Is=2e-7 N=1.05 Rs=0.3)
.model DB D(Is=1e-13 N=1 Rs=0.05)
VB VB 0 {vb}
VRB RBC 0 {rbt or f'DC {rb}'}
BRB VB VBAT I = (v(VB)-v(VBAT))/max(v(RBC),1m)
VFA FA 0 PWL(0 0 {ta} 0 {ta+1e-7} 1)
CVB VBAT 0 {cvb if v81 else 2*cvb}u
R102 VBAT 0 220k
R1011 VBAT 0 1.4meg
BU3 VBAT 0 I = 13u*min(1,max(0,v(VBAT)))
* U3 canal A: listo 450 us despues de VDD > 1,8 V
BRD0 RD0 0 V = v(VBAT) > 1.8 ? 1 : 0
RRD RD0 RD {{450e-6/.693/1e-8}}
CRD RD 0 10n
DRD RD RD0 DB
SHA CA0 0 UV 0 SCA
.model SCA SW(Ron=1 Roff=1e9 Vt=0.39725 Vh=0.00275)
RCA V1 CA0 10k
V1 V1 0 1
BA1 A1 0 V = (v(CA0) < 0.5 && v(RD) > 0.5) ? 1 : 0
RA1 A1 A2 {d(24e-6)}k
CA2 A2 0 1n
BA3 A3 0 V = (v(A2) < 0.5 && v(VBAT) > 0.8) ? 1 : 0
SOA PWR_EN 0 A3 0 SWA
R5 VBAT UV 200k
R6 UV 0 10k
C96 UV 0 {c96 or ("10n" if v0 else "1n")}
R7 PWR_EN UV 88.7k
R4 VBAT PWR_EN 100k
CPE PWR_EN 0 20p
{f'BIP 0 PWR_EN I = (v(PWR_EN) > 1.2 ? {ip} : {ip/3})*(v(VPWR) > 2 ? 1 : 0)' if v0 else ''}
{'RKB VBAT KB 1m' if v0 else f'''VBT BT 0 PWL({btn})
SBT VBAT KB BT 0 SWF
R122 KB 0 100k'''}
C97 KB KICK {c97 or ("100n" if v0 else "22n")}
R112 KICK 0 1meg
D13 0 KICK DS1
D14 KICK KK DS1
R113 KK UV 22k
* U17 (v0.81) o union directa
{'RU17 VBAT VPWR 1m' if v0 else '''BG1 G1 0 V = v(PWR_EN) > (1.18+0.05*(v(GG)>0.5 ? -1 : 1)) ? 1 : 0
RG1 G1 GG ''' + d(3.3e-6) + '''k
CGG GG 0 1n
BSR 0 RA I = v(GG) > 0.5 ? (v(RA) < 8 ? 4.66e-6 : 0) : -min(1,max(0,v(RA)))*1e-1
CRA RA 0 1n
RRA RA 0 1e9
BSW VBAT VPWR I = v(GG) > 0.5 ? max(-20, min(20, (min(v(RA),v(VBAT)) - v(VPWR))/0.08)) : 0
DBS VPWR VBAT DB
BQO VPWR 0 I = v(GG) > 0.5 ? 0 : v(VPWR)/300'''}
CVP VPWR 0 {'0.01' if v0 else cvb}u
* carga de VPWR: U4 medio, con arranque y limite; averia 'u4' = interruptor superior en corto; 'r12' = R12 abierta
BUV UV4 0 V = (v(VPWR) > (v(UVF) > 0.5 ? 3.3 : 3.6) {'&& v(PWR_EN) > (v(UVF) > 0.5 ? 1.17 : 1.21)' if v0 else ''}) ? 1 : 0
RUV UV4 UVF 1k
CUV UVF 0 1n
RSS UVF SSN 100k
CSS SSN 0 10n
DSS SSN UVF DB
BPK 0 P33 I = {'v(FA) > 0.5 ? 0 : ' if f('u4') else ''}(v(UVF) > 0.5 ? max(0, min(5, (({'v(FA) > 0.5 ? v(VPWR) : ' if f('r12') else ''}3.3*min(1,1.02*v(SSN))) - v(P33))*20)) : 0)
BIN VPWR 0 I = {'v(FA) > 0.5 ? 0 : ' if f('u4') else ''}(v(UVF) > 0.5 ? max(0, min(5, (({'v(FA) > 0.5 ? v(VPWR) : ' if f('r12') else ''}3.3*min(1,1.02*v(SSN))) - v(P33))*20)) : 0)*min(1, v(P33)/max(1, v(VPWR))/0.92)
SHS VPWR LX2 FHS 0 SWF
BFHS FHS 0 V = {f('u4')}*v(FA)
RHS LX2 LX {r4s}
L1 LX P33 3.3u
RLX LX 0 1meg
C15 P33 0 60u
BL33 P33 0 I = {iload}*min(1, max(0, v(P33)))
* U16 canal B: +3V3 por 75k y 10k||100k; umbral 0,4 V con 5,5 mV de histeresis
RO1 P33 OV3 75k
RO2 OV3 0 9.0909k
SOB CB0 0 OV3 0 SCB
.model SCB SW(Ron=1 Roff=1e9 Vt=0.39725 Vh=0.00275)
RCB V1 CB0 10k
BB1 B1 0 V = (v(CB0) < 0.5 && v(VBAT) > 1.8) ? {1 if v81 and u16 else 0} : 0
RB1 B1 B2 {d(18e-6)}k
CB2 B2 0 1n
SOB2 PWR_EN 0 B2 0 SWA
* U14 y su averia en corto
BENA EN14 0 V = max(0, min(1, (v({'PWR_EN' if v0 else 'VPWR'})-0.9)*5))
BLDO VPWR VSYS I = v(EN14)*max(0, min(0.41, min((3.85-v(VSYS))*5, (v(VPWR)-v(VSYS))/1.0)))
SFS VPWR VSF FSS 0 SWF
BFS FSS 0 V = {f('u14')}*v(FA) + {f('u14_previo')}
RFS VSF VSYS {r14}
D10 VSYS VPWR DS
CSY VSYS 0 {csys[0]+csys[1]}u
R111 VSYS OVP 100k
R114 OVP 0 10k
COV OVP 0 10p
SOV CC0 0 OVP 0 SCB
RCC V1 CC0 10k
BC1 CC1 0 V = (v(CC0) < 0.5 && v(VBAT) > 1.8) ? {1 if u3b else 0} : 0
RC1 CC1 CC2 {d(18e-6)}k
CC2 CC2 0 1n
VAN AN_EN 0 PWL({an})
R96 AN_EN AN_ON 10k
R17 AN_ON 0 100k
SAN AN_ON 0 CC2 0 SWA
* U5
BH1 H1 0 V = v(AN_ON) > (1.18+0.05*(v(HH)>0.5 ? -1 : 1)) ? 1 : 0
RH1 H1 HH {d(3.3e-6)}k
CHH HH 0 1n
BSS 0 RB I = v(HH) > 0.5 ? (v(RB) < 8 ? 2.1e-6 : 0) : -min(1,max(0,v(RB)))*1e-1
CRB RB 0 1n
RRB RB 0 1e9
BS5 VSYS VANA I = v(HH) > 0.5 ? max(-20, min(20, (min(v(RB),v(VSYS)) - v(VANA))/0.08)) : 0
DB5 VANA VSYS DB
BQ5 VANA 0 I = v(HH) > 0.5 ? 0 : v(VANA)/2500
C73 VANA 0 0.9u
RI1 VANA INV_IN 4.7
CI1 INV_IN 0 {cin}u
BI1 INV_IN 0 I = 17m*min(1,max(0,v(INV_IN)-1))
RI2 VANA VPOS_IN 10
CI2 VPOS_IN 0 8u
BI2 VPOS_IN 0 I = 10m*min(1,max(0,v(VPOS_IN)-1))
RI3 VANA U7_IN {4.7 if v81 else '1m'}
CI3 U7_IN 0 {cin if v81 else 0.9}u
BI3 U7_IN 0 I = 5m*min(1,max(0,v(U7_IN)-1))
{extra}
.options reltol=1e-3 method=gear itl4=200
.save v(VBAT) v(VPWR) v(PWR_EN) v(UV) v(P33) v(VSYS) v(VANA) v(INV_IN) v(VPOS_IN) v(U7_IN) v(AN_ON) v(RBC)
.tran {paso} {fin} 0 {float(paso[:-1])*{'u':1e-6,'n':1e-9}[paso[-1]]} uic
.control
run
wrdata {n}.txt v(VBAT) v(VPWR) v(PWR_EN) v(UV) v(P33) v(VSYS) v(VANA) v(INV_IN) v(VPOS_IN) v(U7_IN) v(AN_ON)
.endc
.end
"""); return n + ".cir"


if __name__ == "__main__":
    L = []
    P = "0 0 5m 0 5.001m 1 65m 1 65.001m 0"          # pulsacion de 60 ms
    REB = "0 0 5m 0 5.001m 1 5.3m 1 5.301m 0 5.9m 0 5.901m 1 6.1m 1 6.101m 0 7m 0 7.001m 1 60m 1 60.001m 0 60.4m 0 60.401m 1 60.6m 1 60.601m 0"
    N = "0 0"
    for r, t in (("10us", 1e-5), ("5ms", 5e-3), ("20ms", .02), ("50ms", .05), ("300ms", .3)):                # A. rampas; en v0.81 se pulsa despues
        vb = f"PWL(0 0 {t} 4.8)"; a = t + .02
        L += [cir(f"A_{r}_v08", False, vb=vb, fin=t + .06), cir(f"A_{r}_v81", vb=vb, fin=t + .1, btn=f"0 0 {a} 0 {a+1e-6} 1 {a+.05} 1 {a+.050001} 0")]
    L += [cir("A_rebote_v81", btn=REB, fin=.12), cir("A_pulsado_siempre_v81", btn="0 0 5m 0 5.001m 1", vb="PWL(0 5 30m 5 60m 3.9 80m 3.9 90m 5)", fin=.12),
          cir("A_pulsar_agotada_v81", vb="PWL(0 0 10u 4.1)", btn=P, fin=.12), cir("A_sin_pulsar_v81", btn=N, fin=.06)]
    for v, s in ((False, "v08"), (True, "v81")):                                                                # B. recuperaciones tras el corte
        for x in (5.0, 5.5, 5.8, 6.6):
            L.append(cir(f"B_salta_{x}_{s}", v, vb=f"PWL(0 0 10u 4.8 40m 4.8 45m 4.0 50m 4.0 50.01m {x})", btn=P.replace("65", "35"), fin=.09))
        L.append(cir(f"B_contacto_{s}", v, vb="PWL(0 0 10u 5.6)", rbt="PWL(0 0.3 40m 0.3 41m 12)", btn=P.replace("65", "35"), iload=.3, fin=.12))   # contacto oxidado: 0,3 a 12 ohm
        L.append(cir(f"B_celda_{s}", v, vb="PWL(0 0 10u 5.0 40m 5.0 80m 3.75)", btn=P.replace("65", "35"), fin=.1))                                # una celda se va a 0 V
        L.append(cir(f"B_quitar_{s}", v, vb="PWL(0 0 10u 5.0)", rbt="PWL(0 0.3 40m 0.3 40.001m 1e6 60m 1e6 60.001m 0.3)", btn=P.replace("65", "35"), fin=.1))   # se quita una pila 20 ms y vuelve
    F = dict(fin=24e-3, ta=20e-3, paso="500n", an="0 0 12m 0 12.01m 3.3", btn="0 0 3m 0 3.001m 1 10m 1 10.001m 0")
    for vb in (5.8, 6.6):                                                                                       # C. U14 en corto
        w = dict(vb=f"PWL(0 0 10u {vb})", **F)
        L.append(cir(f"C_{vb}_v08", False, ev="u14", **w))
        for k in (.5, 1, 2, 4):
            L.append(cir(f"C_{vb}_x{k}_v81", ev="u14", k=k, **w))
        L += [cir(f"C_{vb}_fallo1ohm_v81", ev="u14", r14=.8, **w), cir(f"C_{vb}_sinU3B_v81", ev="u14", u3b=False, **w), cir(f"C_{vb}_previo_v81", ev="u14_previo", **w),
              cir(f"C_{vb}_arranque_v81", ev="u14", **{**w, "ta": 12.9e-3, "fin": 20e-3})]
    for vb in (4.4, 5.8, 6.6):                                                                                  # D. U4 con el interruptor superior en corto o R12 abierta
        w = dict(vb=f"PWL(0 0 10u {vb})", **F)
        for e in ("u4", "r12"):
            L += [cir(f"D_{e}_{vb}_v08", False, ev=e, **w), cir(f"D_{e}_{vb}_v81", ev=e, **{**w, "fin": 40e-3}), cir(f"D_{e}_{vb}_x2_v81", ev=e, k=2, **w)]
    for vb in (4.4, 5.8, 6.6):                                                                                  # D bis. averia presente antes de pulsar; SW4 queda apretado
        for e in ("u4", "r12"):
            for il, tag, x in ((.05, "50mA", {}), (.12, "120mA", {}), (.4, "400mA", {}), (.12, "antes", dict(c96="10n", c97="100n"))): L.append(cir(f"D_previo_{e}_{vb}_{tag}_v81", ev=e, ta=1e-3, vb=f"PWL(0 0 10u {vb})", fin=60e-3, paso="2u", btn="0 0 3m 0 3.001m 1", an="0 0", iload=il, **x))
    for v, s in ((False, "v08"), (True, "v81")):                                                                # E. contacto de una pila que se abre un instante
        for ms in (.1, .2, .5, 1, 3):
            for il in (.12, .3):
                L.append(cir(f"B_micro_{ms}ms_{int(il*1e3)}mA_{s}", v, vb="PWL(0 0 10u 5.0)", rbt=f"PWL(0 0.3 40m 0.3 40.001m 1e6 {40+ms}m 1e6 {40.001+ms}m 0.3)", btn=P.replace("65", "35"), iload=il, fin=60e-3, paso="10u"))
    print(" ".join(L))
