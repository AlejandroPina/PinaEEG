"""Corte por pilas agotadas con enclavamiento (U3 TPS3700, canal A) y protección de VSYS (canal B). Modelo propio.
Batería con resistencia interna rb que se recupera al quitar la carga; carga de potencia constante solo con PWR_EN alto.
OUTA suelta PWR_EN si INA+ > 0,4 V y U3 lleva despierto 450 us (máximo de ficha)."""
b = """corte {n}
.model D4 D(Is=4e-9 N=1.9 Rs=1 Cjo=2p)
.model S1 SW(Ron=0.03 Roff=1e9 Vt=0.5 Vh=0.1)
.model SO SW(Ron=60 Roff=1e8 Vt=0.5 Vh=0.05)
VB B0 0 PWL({vb})
RB B0 B2 {rb}
CR B2 B1 0.5
RR B2 B1 0.15
VSW KS 0 PWL({sw})
S1 B1 VBAT KS 0 S1
BKD KD 0 V = 1-v(KS)
S2 VBAT DIS KD 0 S1
R107 DIS 0 100
CB VBAT 0 18u
R102 VBAT 0 220k
R10 VBAT 0 1.47MEG
BL VBAT 0 I = (v(PWR_EN) > 1.2 ? 1 : 0)*min(1.2, {p}/max(1, v(VBAT)))*(v(VBAT) > 3.3 ? 1 : 0){rad}
R5 VBAT UV {r5}
R6 UV 0 {r6}
C13 UV 0 {cx}
R7 UV PWR_EN {r7}
R4 VBAT PWR_EN 100k
CPE PWR_EN 0 50p
C97 VBAT KC {cy}
R112 KC 0 1MEG
DA 0 KC D4
DB KC KR D4
R113 KR UV 22k
* U3: arranque 450 us con VDD > 1,8 V, umbral {vt} con 5,5 mV de histéresis
BUP UP 0 V = v(VBAT) > 1.8 ? 1 : 0
RUP UP UPQ 1k
CUP UPQ 0 {tup}
BC CO 0 V = (v(UPQ) > 0.63 ? 1 : 0)*(v(UV) > {vt} - 0.0055*(v(CQ) > 0.5 ? 1 : 0) ? 1 : 0)
RC CO CQ 1k
CC CQ 0 15n
BK KO 0 V = 1 - v(CQ)
SO PWR_EN 0 KO 0 SO
.options reltol=1e-3 method=gear
.tran 5u {fin} 0 20u uic
.control
run
wrdata {n}.txt v(VBAT) v(PWR_EN) v(UV) v(B1)
.endc
.end
"""
base = dict(rb=.25, sw="0 0 5m 0 5.001m 1", p=.45, r5="200k", r6="10k", r7="88.7k", cx="10n", cy="100n", vt=.4, tup="450n", rad="", fin="0.4")
C = {}
for v in (4.3, 4.6, 4.8, 5.8, 6.6, 7.2): C[f"on_{int(v*10)}"] = dict(vb=f"0 {v}")
for j, k in enumerate((dict(vt=.396), dict(vt=.404, tup="450n"), dict(cx="12n", cy="70n", vt=.404), dict(tup="150n"))): C[f"on_tol{j}"] = dict(vb="0 4.4", **k)
C["on_lento"] = dict(vb="0 0 10m 0 14m 4.8", sw="0 1"); C["on_rebotes"] = dict(vb="0 4.8", sw="0 0 5m 0 5.001m 1 5.3m 1 5.301m 0 5.6m 0 5.601m 1 6.4m 1 6.401m 0 7m 0 7.001m 1")
for rb in (.1, .4, 1.0): C[f"agota_rb{rb}"] = dict(vb="0 4.9 0.1 4.9 0.5 4.0 0.52 4.0 0.6 5.0 1.2 5.2", rb=rb, fin="1.2")
C["agota_72"] = dict(vb="0 4.9 0.1 4.9 0.5 4.0 0.6 4.0 0.65 7.2 1.2 7.2", fin="1.2")
C["agota_salto"] = dict(vb="0 4.9 0.1 4.9 0.5 4.0 0.6 4.0 0.600005 4.5 1.0 4.5", fin="1.0")
C["rearme"] = dict(vb="0 4.9 0.1 4.9 0.3 4.0 0.35 4.8 1 4.8", sw="0 0 5m 0 5.001m 1 0.5 1 0.500001 0 0.6 0 0.600001 1", fin="0.9")
C["radio"] = dict(vb="0 4.7", rad=" + (time > 0.1 ? 1 : 0)*0.5*(sin(6283*time*20) > 0.6 ? 1 : 0)", rb=.4)
C["radio_1ms"] = dict(vb="0 4.7", rad=" + (time > 0.1 ? 1 : 0)*0.6*(sin(6283*time*0.4) > 0.8 ? 1 : 0)", rb=.4)
C["conm_72"] = dict(vb="0 7.2", sw="0 0 5m 0 5.001m 1 0.2 1 0.200001 0 0.25 0 0.250001 1")
if __name__ == "__main__":
    for n, k in C.items(): open(n + ".cir", "w").write(b.format(n=n, **{**base, **k}))
    print(" ".join(n + ".cir" for n in C))
