"""Corte independiente por sobrecorriente de U11, v0.86 (propuesta, no esta en el esquema). Circuito completo de casos_v086_analogica.py.
Mide la corriente media de R73 (VANA -> INV_IN), filtra con tau y, si pasa de iu, corta y enclava. Dos formas:
  "integrado": apaga U5 (toda la rama analogica; en el equipo tiraria de WINB y ademas apagaria U3).  "externo": abre la rama de R73 con un rele de estado solido, retardo tr.
El enclavado es ideal; el real, de WINB, es el de casos_v084_corte.py. tau=None: solo mide.
Uso: python casos_v086_limite.py ; python lanza.py 12 z_x_l_*.cir ; python analiza_v086_limite.py z_x_l_*.txt"""
import casos_v08 as c8
from casos_v086_analogica import x
SAL = "v(NIN) v(AVSS) v(AVDD) v(VSYS) v(VANA) v(VINV) v(NEG) v(NQ) v(FI) v(LI)"
def l(n, forma="integrado", tau=15e-3, iu=.040, tr=20e-6, r=None, lento=None, ron=1.3, falla="NIN 0", **k):
    if r is not None: k.update(ev="inv_corto", falla=falla, lim=k.get("lim", .62))
    f = x("l_" + n, **k); t = open(f, encoding="latin1").read()
    def s(a, b, m=1):
        nonlocal t; assert t.count(a) == m, (a, t.count(a)); t = t.replace(a, b)
    if t.count(".model SW SW(Ron=1.0 "): s(".model SW SW(Ron=1.0 ", f".model SW SW(Ron={ron} ")   # los casos "peor" y "corte" ya traen la suya
    if r is not None:
        s(".model SWF SW(Ron=0.3 ", f".model SWF SW(Ron={r} ")
        if lento: s(f"SA {falla} FA 0 SWF", f"BSA {falla.split()[0]} 0 I = v({falla.split()[0]})*v(FA)*v(FA)/{r}"); s("PWL(0 0 0.015 0 0.015000999999999999 1)", f"PWL(0 0 0.015 0 {.015 + lento} 1)")
    cond = "" if tau is None or forma != "integrado" else " && v(LI) < 0.5"
    s("&& v(L1) < 0.5) ? 1 : 0", f"&& v(L1) < 0.5{cond}) ? 1 : 0")
    if forma == "externo" and tau is not None: s("RIN VANA VINV 4.7", "BRX VANA VINX I = min(0.7, max(-0.7, (v(VANA)-v(VINX))*2))*(1 - min(1, max(0, v(LI))))\nCVX VINX 0 1n\nRVXL VANA VINX 10meg\nRIN VINX VINV 4.2"); med = "(v(VINX)-v(VINV))/4.2"
    else: med = "(v(VANA)-v(VINV))/4.7"
    T = tau or 5e-3
    s(".options reltol", f"""BFI0 FI0 0 V = {med}
RFI FI0 FI {T/1e-7:.6g}
CFI FI 0 100n
BLI LI0 0 V = (v(FI) > {iu} || v(LI) > 0.5) ? 1 : 0
RLI LI0 LI {tr/1e-9/.693:.6g}
CLI LI 0 1n
.options reltol""")
    s("v(NIN) v(AVSS) v(AVDD) v(DVDD) v(VSYS) v(VPI) v(NEG) i(VRP) i(VB) v(VANA) v(ENP)", SAL, 2); open(f, "w", encoding="latin1").write(t); return f
if __name__ == "__main__":
    P = c8.P; b = dict(ta=39e-3, fin=40e-3, tref=11e-3, tau=None); L = []
    # consumo normal y arranque, sin cortar
    L += [l("sano_nom", **b), l("sano_dig10", dig=10, **b), l("sano_i25", i=25e-3, **b), l("sano_peor", i=25e-3, **b, **P), l("sano_corte", vbt=4.10, i=25e-3, **b, **P), l("sano_i25_0C", i=25e-3, temp=0, vto=1.45, **b)]
    L += [l(f"sano_re{m}", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(32+m)*1e-3, tref=11e-3, i=25e-3, tau=None) for m in (1, 5, 50)]
    F = dict(tref=11e-3, fin=70e-3, i=10e-3)
    for fo in ("integrado", "externo"):
        L += [l(f"{fo}_sano", forma=fo, i=25e-3, ta=69e-3, fin=70e-3, tref=11e-3)]
        L += [l(f"{fo}_previo_r{r}", forma=fo, r=r, ta=1e-6, **F) for r in (.02, 10, 47, 68)] + [l(f"{fo}_brusco_r{r}", forma=fo, r=r, **F) for r in (.02, 10, 47, 68, 100)]
        L += [l(f"{fo}_lento_r{r}", forma=fo, r=r, lento=20e-3, **F) for r in (1, 47)] + [l(f"{fo}_VaOUT", forma=fo, r=.3, falla="VINV NEG", **F), l(f"{fo}_VaOUT_previo", forma=fo, r=.3, falla="VINV NEG", ta=1e-6, **F), l(f"{fo}_INVINmasa", forma=fo, r=.1, falla="VINV 0", **F)]
    L += [l(f"integrado_tau{int(T*1e3)}_{a}", tau=T, **k, **F) for T in (10e-3, 20e-3) for a, k in (("previo_r0.02", dict(r=.02, ta=1e-6)), ("brusco_r47", dict(r=47)), ("Q9corto_VaOUT_0C", dict(r=.3, falla="VINV NEG", q9="corto", temp=0)))]
    L += [l("integrado_Q9corto_VaOUT_previo_0C", r=.3, falla="VINV NEG", q9="corto", temp=0, ta=1e-6, **F)]
    L += [l("integrado_Q9corto_VaOUT_0C", r=.3, falla="VINV NEG", q9="corto", temp=0, **F), l("integrado_ron0.6_previo", r=.02, ron=.6, ta=1e-6, **F), l("integrado_ron2.9_previo", r=.02, ron=2.9, ta=1e-6, **F)]
    print(" ".join(L))
