"""Crea los .cir de U5 (TPS61023) y U4 (TPS63802) en la carpeta actual y escribe sus nombres.

Hacen falta u5.lib y u4.lib, creados con adapta.py a partir de los modelos de TI (no se incluyen: licencia de TI).
Capacidades EFECTIVAS (ya descontada la pérdida por tensión), consumo analógico supuesto de 10 mA.
"""
OPT = "reltol=5e-3 abstol=1u vntol=100u itl4=200 cshunt={cs} method=gear"


def escribe(n, cuerpo, senales, fin, cs):
    s = " ".join(senales)
    open(n + ".cir", "w").write(f"{n}\n{cuerpo}.options {OPT.format(cs=cs)}\n.save {s}\n.tran 20n {fin}u 0 20n\n"
                                f".control\nrun\nwrdata {n}.txt {s}\n.endc\n.end\n")
    return n + ".cir"


def u5(n, vsys, cout, r16, serie, salto, cs="1e-12"):
    """cout en uF efectivos; serie = líneas entre V5P3 (VOUT) y V5P3_F (VF)."""
    return escribe(n, f""".include u5.lib
.param ss=0
V1 VB 0 PWL(0 0 50u {vsys})
RB VB VIN 0.1
XCI VIN 0 CESR PARAMS: C=12u ESR=3m IC=0 X=1
VE EN 0 PWL(0 0 150u 0 151u 3.3)
XL VIN SW LDCR PARAMS: L=1u DCR=20m
XU EN FB 0 SW VIN VOUT TPS61023_SCHEMATIC
R15 VOUT FB 47k
R16 FB 0 {r16}
XC18 VOUT 0 CESR PARAMS: C={cout}u ESR=3m IC=0 X=1
C21 VOUT 0 0.6u
{serie}
XC19 VF 0 CESR PARAMS: C=4u ESR=3m IC=0 X=1
BU6 VF 0 I = v(VF) > 1 ? 9m : 9m*max(v(VF),0)
RU7 VOUT 0 5k
VS CT 0 PWL(0 0 1300u 0 1301u 1 1600u 1 1601u 0)
BS VOUT 0 I = {salto}*v(CT)
""", ("v(vout)", "v(sw)", "v(fb)", "i(v1)", "v(vf)", "v(vin)"), 2000, cs)


def u4(n, vsys, t1, t2, fin, extra=False, cs="1e-12"):
    red = "XC67 V33 0 CESR PARAMS: C=20u ESR=3m IC=0 X=1\nLP VOUT V3A 5n\nRP V3A V33 10m" if extra else "RP VOUT V33 1m"
    return escribe(n, f""".include u4.lib
V1 VB 0 PWL(0 0 20u {vsys})
RB VB VIN 0.1
XCI VIN 0 CESR PARAMS: C=12u ESR=3m IC=0 X=1
VE EN 0 PWL(0 0 40u 0 41u 3.3)
XL L1 L2 LDCR PARAMS: L=0.47u DCR=14m
XU 0 EN FB 0 L1 L2 EN PG VIN VOUT TPS63802_TRANS
RPG PG VOUT 100k
XC VOUT 0 CESR PARAMS: C=19.2u ESR=2m IC=0 X=1
{red}
R1 VOUT FB 511k
R2 FB 0 91k
RL V33 0 55
VS CT 0 PWL(0 0 {t1}u 0 {t1 + 1}u 1 {t2}u 1 {t2 + 1}u 0)
BS V33 0 I = 0.4*v(CT)
""", ("v(vout)", "v(l1)", "v(fb)", "i(v1)", "v(l2)", "v(vin)"), fin, cs)


FERRITA = "LFB VOUT VA 1.5u\nRDC VA VF 0.15\nRFB VOUT VA 600"       # inductancia y resistencia supuestas
R22 = "RFB VOUT VF 2.2"
f = [u5("actual_37", 3.7, 6.5, "5.9k", FERRITA, .05)]
for v in (3.3, 3.7, 4.4):
    f += [u5(f"prop_{v*10:.0f}", v, 19.5, "6.04k", R22, .05), u5(f"prop_{v*10:.0f}s", v, 19.5, "6.04k", R22, .3)]
f += [u5("prop_37c", 3.7, 19.5, "6.04k", R22, .05, "3e-13")]         # comprobación numérica
f += [u4("u4_32", 3.2, 450, 495, 545), u4("u4_34", 3.4, 450, 495, 545), u4("u4_37", 3.7, 560, 660, 760),
      u4("u4_44", 4.4, 560, 660, 760), u4("u4_37x", 3.7, 560, 660, 760, True), u4("u4_37c", 3.7, 560, 660, 760, cs="1e-13")]
print(" ".join(f))
