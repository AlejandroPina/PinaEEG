"""Las 4 pilas al reves con el equipo aun cargado, en la v0.8. Datos de la ficha AO3407A rev. 5.1: Vth 1,4-2,4 V, 48/78 mohm, Ciss 520 pF, Rg 7,5 ohm, 25 A
en pulso, 30 V. SMAJ12CA: 13,3-14,7 V, 19,9 V a 20,1 A. AOS no publica modelo SPICE ni energia de avalancha: es un modelo propio.
rb = pilas + PTC + cables + contactos. Hasta 0,1 ohm es irreal: solo 4 pilas (unos 25 mohm cada una) ya lo consumen."""
base = """inversion {n}
.model MP PMOS(Level=1 Vto=-{vth} Kp=7 Rd=10m Rs=10m Rg=7.5 Cgso=450p Cgdo=65p)
.model DB D(Is=1e-12 N=1 Rs=30m Bv=30 Ibv=250u Cjo=300p)
.model DT D(Is=1e-12 N=1 Rs=0.26 Bv=14.7)
VB BP 0 -{v}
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
C12 VBAT CX 20u IC={vi}
RC CX 0 5m
R102 VBAT 0 60k
.options reltol=1e-3 method=gear
.tran 5n 0.25m 0 10n uic
.control
run
wrdata {n}.txt v(VBAT) v(BIN) i(LB)
.endc
.end
"""
C = {f"r{vi}_{vth}_{lb}_{rb}": dict(v=6.6, vi=vi, vth=vth, lb=lb, rb=rb) for vi in (6.6, 4.2, 2.4, 1.3) for vth in (1.4, 2.4) for lb in ("100n", "600n") for rb in (.1, .25, .4)}
if __name__ == "__main__":
    for n, k in C.items(): open(n + ".cir", "w").write(base.format(n=n, **k))
    print(" ".join(n + ".cir" for n in C))
