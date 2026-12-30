"""Cuatro pilas al reves e insercion normal con AO3407A (v0.8) y AO4407A (v0.81). Modelo PROPIO con datos de ficha (AOS no publica SPICE).
AO4407A rev. 11.1: Vth 1,7-3,0 V, 13/17 mohm a 10/6 V, Ciss 2060 pF, Crss 295 pF, Rg 2,4 ohm, 60 A en pulso, avalancha repetitiva 26 A y 101 mJ (0,3 mH).
v0.81: 10 uF en VBAT y 10 uF tras U17 (80 mohm). El reves cambia al instante y con VBAT cargada: peor que lo que puede hacer una mano.
Uso: python casos_pilas_v081.py lista ; python casos_pilas_v081.py lee *.txt"""
import sys
M = {"3407": ("Kp=7 Rd=10m Rs=10m Rg=7.5 Cgso=450p Cgdo=65p", (1.4, 2.4), 25), "4407": ("Kp=25 Rd=2m Rs=2m Rg=2.4 Cgso=1700p Cgdo=295p", (1.7, 3.0), 60)}
base = """pilas81 {n}
.model MP PMOS(Level=1 Vto=-{vth} {m})
.model DB D(Is=1e-12 N=1 Rs=20m Bv=30 Ibv=250u Cjo=300p)
.model DT D(Is=1e-12 N=1 Rs=0.26 Bv=14.7)
VB BP 0 {v}
RB BP B1 {rb}
LB B1 B2 {lb}
SB B2 BIN K 0 SW
.model SW SW(Ron=5m Roff=1e9 Vt=0.5 Vh=0.1)
VK K 0 PWL(0 0 0.1m 0 0.1001m 1)
CIN BIN 0 100p
M1 BIN G VBAT VBAT MP W=1 L=1
DBD BIN VBAT DB
RG G 0 100
DT1 BIN TM DT
DT2 0 TM DT
C12 VBAT CX {c1}u IC={vi}
RC CX 0 5m
{c2}
R102 VBAT 0 60k
.options reltol=1e-3 method=gear
.tran 5n 0.25m 0 10n uic
.control
run
wrdata {n}.txt v(VBAT) v(BIN) i(LB)
.endc
.end
"""
if sys.argv[1] == "lista":
    L = []
    for q, (m, vs, _) in M.items():
        for vth in vs:
            for vi in (6.6, 5.8, 4.2, 1.3):
                for rb in (.15, .25, .4):
                    n = f"{q}_{vi}_{vth}_{rb}"; L.append(n + ".cir")
                    open(n + ".cir", "w").write(base.format(n=n, m=m, vth=vth, v=-max(vi, 5.8), vi=vi, rb=rb, lb="100n", c1=20 if q == "3407" else 10,
                                                            c2="" if q == "3407" else f"C93 VP CY 10u IC={vi}\nRCY CY 0 5m\nR17 VBAT VP 80m"))
        for c in (20, 10):   # conexion normal con SW1: corriente por el contacto
            n = f"bien_{q}_{c}uF"; L.append(n + ".cir"); open(n + ".cir", "w").write(base.format(n=n, m=m, vth=vs[0], v=5.8, vi=0, rb=.25, lb="100n", c1=c, c2=""))
    print(" ".join(L))
else:
    import numpy as np
    for f in sys.argv[2:]:
        d = np.loadtxt(f); t, vb, bi, i = d[:, 0], d[:, 1], d[:, 3], d[:, 5]; dt = np.gradient(t); lim = 25 if "3407" in f else 60
        p = np.abs((bi - vb)*i); print(f"{f[:-4]:20s} pico {np.abs(i).max():5.1f} A (limite {lim}); tiempo por encima {dt[np.abs(i) > lim].sum()*1e6:.2f} us; Vds max {np.abs(bi-vb).max():.1f} V; energia Q6 {(p*dt).sum()*1e3:.2f} mJ; I2t {(i*i*dt).sum()*1e3:.1f} mA2s; VBAT min {vb.min():.2f}")
