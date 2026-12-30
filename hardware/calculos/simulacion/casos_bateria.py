"""Q6 (AO3401A) contra bateria al reves. Modelo generico con Vth y resistencia de la ficha, no el del fabricante.
La bateria (120 mohm, 100 nH; se prueba 20 a 300 nH) se conecta en 1 ms. Cargador BQ24074: 7,5 mA con VBAT < 1,8 V; 40 mA hasta 3 V; 324 mA por encima.
No incluye la parada por temperatura, que ademas actuaria con la bateria al reves (NTC a negativo)."""
base = """bateria {n}
.model MP PMOS(Level=1 Vto={vth} Kp=12 Rd=15m Rs=15m Cgso=800p Cgdo=80p)
.model DB D(Is=1e-12 N=1 Rs=30m)
VB BP 0 {v}
RB BP B1 0.12
LB B1 B2 {lb}
SB B2 BIN K 0 SW
.model SW SW(Ron=5m Roff=1e9 Vt=0.5 Vh=0.1)
VK K 0 PWL(0 0 1m 0 1.0001m 1)
CIN BIN 0 100p
RIN BIN 0 1e8
M1 BIN G VBAT VBAT MP W=1 L=1
DBD BIN VBAT DB
RG G 0 {rg}
{ds}
C12 VBAT CX 8u IC={vi}
RC CX 0 5m
RL VBAT 0 47k
{carga}
{cons}
.options reltol=1e-3 method=gear
.tran 20n 6m 0 {paso} uic
.control
run
let ib = i(VB)
let pq = (v(BIN)-v(VBAT))*(-ib)
wrdata {n}.txt v(VBAT) v(BIN) i(VB) pq
.endc
.end
"""
CH = "BCH 0 VBAT I = max(0, min(1, (4.25-v(VBAT))*20))*(7.5m + 32.5m*max(0,min(1,(v(VBAT)-1.75)*10)) + 284m*max(0,min(1,(v(VBAT)-2.95)*10)))"
DS = ".model DS D(Is=2e-7 N=1.05 Rs=0.15)\nDCL 0 VBAT DS"
CO = "RCO VBAT 0 {r}"
c = {"bien": dict(v=3.7, vi=0, carga="", cons=CO.format(r=12)), "bien_agotada": dict(v=3.0, vi=0, carga="", cons=CO.format(r=10)),
     "bien_cargando": dict(v=3.7, vi=4.2, carga=CH, cons=""), "al_reves": dict(v=-4.2, vi=0, carga="", cons=""),
     # Bateria al reves con tension residual en VBAT: 4,2 V es el peor caso (cambio inmediato); la descarga R102 la baja despues
     **{f"reves_resto_{r}V_vth{vt}_{lb}": dict(v=-4.2, vi=r, carga="", cons="", vth=-vt, lb=lb)
        for r in (4.2, 1.8, 1.0, 0.5, 0.3, 0.1) for vt in (0.5, 1.3) for lb in ("20n", "300n")},
     "al_reves_cargador": dict(v=-4.2, vi=4.2, carga=CH, cons="")}
if __name__ == "__main__":
    for n, k in c.items():
        open(n + ".cir", "w").write(base.format(n=n, **{"vth": -1.3, "paso": "100n", "lb": "100n", "rg": "10k", "ds": "", **k}))
    print(" ".join(n + ".cir" for n in c))
