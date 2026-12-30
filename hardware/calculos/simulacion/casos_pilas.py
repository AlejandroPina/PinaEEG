"""Q6 (AO3407A) y D11 (TVS SMAJ12CA) con las 4 pilas AA al reves, y encendido normal. Modelo generico con datos de ficha, no el del fabricante.
VBAT ya cargado (vi) y cambio inmediato; R de pilas, portapilas, PTC y cables 0,1 a 0,4 ohm; L 20 a 600 nH. Limite: -0,3 V en la entrada de U15."""
base = """pilas {n}
.model MP PMOS(Level=1 Vto={vth} Kp=6 Rd=20m Rs=20m Cgso=700p Cgdo=90p)
.model DB D(Is=1e-12 N=1 Rs=30m Bv=32)
.model DT D(Is=1e-12 N=1 Rs=0.25 Bv=14)
VB BP 0 {v}
RB BP B1 {rb}
LB B1 B2 {lb}
SB B2 BIN K 0 SW
.model SW SW(Ron=5m Roff=1e9 Vt=0.5 Vh=0.1)
VK K 0 PWL(0 0 0.1m 0 0.1001m 1)
CIN BIN 0 100p
M1 BIN G VBAT VBAT MP W=1 L=1
DBD BIN VBAT DB
RG G 0 {rg}
DT1 BIN TM DT
DT2 0 TM DT
C12 VBAT CX {cv}u IC={vi}
RC CX 0 5m
R102 VBAT 0 100k
{cons}
.options reltol=1e-3 method=gear
.tran 5n {fin} 0 {paso} uic
.control
run
let ib = i(VB)
let pq = (v(BIN)-v(VBAT))*(-ib)
wrdata {n}.txt v(VBAT) v(BIN) i(VB) pq
.endc
.end
"""
c = {f"r{v}_{vi}_{vth}_{lb}_{rb}_{cv}": dict(v=-v, vi=vi, vth=-vth, lb=lb, rb=rb, cv=cv)
     for v in (7.3, 5.8, 2.4) for vi in (7.3, 4.5, 0) for vth in (1.0, 2.4) for lb in ("20n", "600n") for rb in (.1, .4) for cv in (8, 18)}
c |= {f"rg10k_{lb}": dict(v=-7.3, vi=5.8, vth=-1.0, lb=lb, rb=.1, rg="10k") for lb in ("20n", "600n")}
c |= {f"bien_{v}_{vi}": dict(v=v, vi=vi, vth=-2.4, cons=f"RCO VBAT 0 {v/.15:.0f}", fin="5m", paso="500n") for v, vi in ((4.0, 0), (4.8, 0), (4.8, 3), (5.8, 0), (7.3, 0))}
if __name__ == "__main__":
    for n, k in c.items():
        open(n + ".cir", "w").write(base.format(n=n, **{"rb": .1, "lb": "600n", "rg": "100", "cv": 18, "cons": "", "fin": "0.4m", "paso": "20n", **k}))
    print(" ".join(n + ".cir" for n in c))
