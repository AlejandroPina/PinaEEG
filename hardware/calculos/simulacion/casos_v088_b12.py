"""B12, segunda version (v0.88). Placa de validacion SIN U4 y sin U9, tarjeta ni USB. Sobre casos_v087_corte.py, con R73 quitada y pilas a 4,6 V.
+3V3 externa: fuente que solo empuja, limite 50 mA, 0,1 ohm, contra 78 uF y la carga que queda: U2 (10 mA, supuesto) y las resistencias a masa o a redes apagadas. AN_EN: fuente propia tras 100 ohm, a 0 V hasta que todo esta estable.
s_*: secuencias. r_iny: 0,1 V/s, desde 0,48 V. r_corr: unos 4,8 mA/s desde 36 mA, casi cinco veces mas rapido que el procedimiento (1 mA/s): el retraso del filtro es mayor que en el banco. t_*: averias de los diodos. d_*: multimetro con la placa apagada (1 mA, tope 2,5 V).
Uso: python casos_v088_b12.py ; python lanza.py 14 y_*.cir w_v_*.cir ; python casos_v088_b12.py *.txt"""
import sys, re, numpy as np
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        d = np.loadtxt(f, ndmin=2); c = f[:-4]
        if c[0] == "y":
            v = d[-1]; print(f"{c[2:]:34s} {v[1]:+.3f} V con {abs(v[3])*1e3:.3f} mA; ILIM_N a masa {v[5]:+.2f} V"); continue
        t = d[:, 0]; vb, pw, p3, sy, va, vs, vp, im, mf, an, il, ij, ix, ia = (d[:, k] for k in range(1, 28, 2)); n = c[4:]; A = lambda x: min(len(t) - 1, int(np.searchsorted(t, x)))
        if n[0] == "r":     # se lee 1 ms antes de caer PWR_EN: al abrir U5, VANA ya baja
            z = np.where((t > .3) & (pw < .4))[0]; k = A(t[z[0]] - 1e-3) if len(z) else -1; print(f"{n:26s} " + (f"corta con TP30 {mf[k]*1e3:.1f} mV e I en R177 {(va-vs)[k]*1e3:.2f} mA" if len(z) else f"no corta; I maxima {(va-vs).max()*1e3:.1f} mA")); continue
        T = [float(x) for x in re.search(r"^\* instantes (.*)$", open(c + ".cir", encoding="latin1").read(), re.M)[1].split()]
        print(f"{n:26s} I de +3V3 max {ix.max()*1e3:.1f} mA; AN_EN {np.abs(ia).max()*1e3:.2f} mA")
        for x in T: k = A(x - 1e-3); print(f"   {x*1e3:6.0f} ms: VBAT {vb[k]:.2f} PWR_EN {pw[k]:.2f} VPWR {vp[k]:.2f} VSYS {sy[k]:.2f} +3V3 {p3[k]:.2f} | TP31 {il[k]:.2f} AN_ON {an[k]:.2f} TP30 {mf[k]*1e3:.0f} mV")
    raise SystemExit
from casos_v087_corte import w
def b(n, p33="0 0 50m 0 60m 3.3", an="0 0 100m 0 100.1m 3.3", vbon="0 0.3", ij="0 0", ijsw="0 1", rl=None, T=(.04, .09, .14), fin=.2, vb=4.6, vth=.4, hb=.0055, af=.3945, ah=.0055, iu2=.010, sw4="", c109=1, **k):
    f = w("v_" + n, vb=vb, btn="0 0 5m 0 5.001m 1 8m 1 8.001m 0" + sw4, fin=fin, i=0, ck=c109, **k); t = open(f, encoding="latin1").read()
    def r(a, c, m=1):
        nonlocal t; assert t.count(a) == m, (a, t.count(a)); t = t.replace(a, c)
    r("RI1 INVS INV_IN 3.9", "* R73 quitada\nRI1X INV_IN 0 1e9"); r("(v(I1) > 0.5 ? 0.4-0.0055 : 0.4)", f"(v(I1) > 0.5 ? {vth-hb} : {vth})"); r("(v(P33)*10/74.9 < 0.394 && v(VBAT) > 1.8)", f"(v(P33)*10/74.9 < (v(M1) > 0.5 ? {af+ah} : {af}) && v(VBAT) > 1.8)")
    t, c = re.subn(r"^(BPK|BIN|L1|BL33|VAN|C15|VRB|SHS|BFHS|RHS) .*$", r"* \1 quitada", t, flags=re.M); assert c == 10, c
    x = f"""* instantes {' '.join(map(str, T))}
VRB RBC 0 PWL({vbon})
VS3 S3 0 PWL({p33})
BX3 0 P33 I = max(0, min(0.05, (v(S3)-v(P33))/0.1))
C15 P33 0 78u
BLX P33 0 I = {iu2}*min(1, max(0, v(P33))/2) + v(P33)/20k
VAN AN0 0 PWL({an})
RAN AN0 AN_EN 100
BIA IA 0 V = (v(AN0)-v(AN_EN))/100
BIX IX 0 V = max(0, min(0.05, (v(S3)-v(P33))/0.1))
RVM1 IMF 0 10meg
RVM2 ILIM 0 10meg
RVM3 AN_ON 0 10meg
RVM4 PWR_EN 0 10meg
VIJ IJ 0 PWL({ij})
VSJ SJ 0 PWL({ijsw})
SJ1 IJ IJ2 SJ 0 SWF
RIJ IJ2 IMF 10k
"""
    if rl: x += f"VRL RLT 0 PWL({rl})\nBRL INVS 0 I = v(RLT)*v(INVS)\n"      # conductancia en siemens
    r(".options reltol", x + ".options reltol"); r("v(INV_IN) v(IMON)", "v(VPWR) v(IMON)", 2); r("v(ILIM) v(FA)", "v(ILIM) v(IJ) v(IX) v(IA)", 2)
    if fin > 1: t = re.sub(r"^\.tran .*$", f".tran 200u {fin} 0 200u uic", t, flags=re.M)
    open(f, "w", encoding="latin1").write(t); return f
J = dict(ij="0 0 150m 0 160m 0.6", ijsw="0 1 300m 1 300.1m 0", T=(.04, .09, .14, .29, .39), fin=.4)
# orden escrito: SJ1 abierto al arrancar, inyeccion de 150 a 300 ms, abierto otra vez, SW4 a 350 ms, carga de 75 ohm a 450 ms, y apagado
L = [b("s_correcta", ij="0 0 150m 0 160m 0.6 300m 0.6 310m 0", ijsw="0 0 150m 0 150.1m 1 300m 1 300.1m 0", rl="0 0 450m 0 450.01m 0.013333 560m 0.013333 560.1m 0", sw4=" 350m 0 350.1m 1 353m 1 353.1m 0", an="0 0 100m 0 100.1m 3.3 580m 3.3 580.1m 0", p33="0 0 50m 0 60m 3.3 600m 3.3 600.1m 0", vbon="0 0.3 640m 0.3 640.1m 1e7", T=(.04, .09, .14, .29, .34, .44, .55, .59, .7), fin=.7)]
L += [b("s_inyeccion_conectada_a_0V", ij="0 0 150m 0 160m 0.6", ijsw="0 1 300m 1 300.1m 0", an="0 0 100m 0 100.1m 3.3 400m 3.3 400.1m 0", p33="0 0 50m 0 60m 3.3 450m 3.3 450.1m 0", vbon="0 0.3 500m 0.3 500.1m 1e7", T=(.04, .09, .14, .29, .39, .44, .49, .6), fin=.6)]   # fallo de conexion: SJ1 cerrado con la fuente a 0 V hasta 150 ms
L += [b("s_solo_3V3_sin_pilas", vbon="0 1e7", T=(.09, .2), an="0 0"), b("s_todo_menos_pilas", vbon="0 1e7", ij="0 0 120m 0.6", T=(.09, .14, .2)), b("s_solo_AN_EN", vbon="0 1e7", p33="0 0", T=(.09, .2))]
L += [b("s_se_van_las_pilas", vbon="0 0.3 150m 0.3 150.1m 1e7", T=(.14, .16, .4), fin=.4), b("s_se_va_3V3", p33="0 0 50m 0 60m 3.3 150m 3.3 150.1m 0", T=(.14, .16, .4), fin=.4), b("s_3V3_en_su_limite", iu2=.060, T=(.09, .14, .2)), b("s_AN_EN_antes_de_3V3", an="0 0 20m 0 20.1m 3.3", T=(.04, .09, .2)), b("s_inyeccion_antes_de_SW4", ij="0 0.6", T=(.04, .09, .2))]
E_ = {"d23": "D23", "d24": "D24"}
L += [b("t_sano", **J, sw4=" 350m 0 350.1m 1 353m 1 353.1m 0")] + [b(f"t_{d}_{a}", **J, **{d: a}) for d in E_ for a in ("abierto", "corto")] + [b("t_salida_abierta", **J, sal=False)]
for v, h in ((.396, .009), (.404, .012)):
    L += [b(f"r_iny_{v}_c{c}", ij="0 0 150m 0 151m 0.48 300m 0.48 1.0 0.55", fin=1.01, vth=v, hb=h, c109=c) for c in (.75, 1.25)] + [b(f"r_corr_{v}_c{c}", rl="0 0 150m 0 151m 0.0094 300m 0.0094 2.05 0.0116", fin=2.06, ijsw="0 0", vth=v, hb=h, c109=c) for c in (.75, 1.25)]
L += [b("r_corr_CON_inyeccion_a_0V", rl="0 0 150m 0 151m 0.0133", fin=.5), b("c_120", rl="0 0 150m 0 151m 0.00833", ijsw="0 0", fin=.5, T=(.5,)), b("c_75", rl="0 0 150m 0 151m 0.01333", ijsw="0 0", fin=.5, T=(.5,))]   # fuente a 0 V tras 10 k: anula el detector
# multimetro, placa apagada y descargada
DM = ".model DX D(Is=2.5n N=1.75 Rs=0.6)\n.model DE D(Is=1e-13 N=1 Rs=5)\n"
def y(n, p, m, d23="ok", d24="ok", esp=False, vbat0=True):
    dio = lambda nom, a, e: {"ok": f"{nom} {a} ILIM DX\n", "abierto": "", "corto": f"R{nom} {a} ILIM 0.1\n"}[e]
    c = f"y_{n}\n" + DM + f"BM {m} {p} I = 1m*min(1, max(0, (2.5-(v({p})-v({m})))*20))\n" + dio("D23", "AN_ON", d23) + dio("D24", "PWR_EN", d24) + f"""DU20 0 ILIM DE
DU20A 0 AN_ON DE
DU3 0 PWR_EN DE
D18 AN_ON WINB DX
D19 PWR_EN WINB DX
DU18 0 WINB DE
R17 AN_ON 0 100k
R96 AN_ON AN_EN 10k
R4 PWR_EN VBAT 100k
R7 PWR_EN UV 88.7k
R5 VBAT UV 200k
R6 UV 0 10k
RVB VBAT 0 {10 if vbat0 else '180k'}
RL1 ILIM 0 1e9
RL2 WINB 0 1e9
{'DESP AN_EN P33 DE' if esp else 'RAE AN_EN 0 1e9'}
RP33 P33 0 100
BV VM 0 V = v({p})-v({m})
BI IM 0 V = 1m*min(1, max(0, (2.5-(v({p})-v({m})))*20))
.tran 10u 20m uic
.control
run
wrdata y_{n}.txt v(VM) v(IM) v(ILIM)
.endc
.end
"""
    open(f"y_{n}.cir", "w").write(c.replace("DU20 0 ILIM DE", "CX ILIM 0 1n\nCX2 AN_ON 0 1n\nCX3 PWR_EN 0 1n\nCX4 WINB 0 1n\nDU20 0 ILIM DE")); return f"y_{n}.cir"
for esp in (False, True):
    e = "_montada" if esp else ""
    for k, kw in (("sano", {}), ("D23_abierto", dict(d23="abierto")), ("D24_abierto", dict(d24="abierto")), ("D23_corto", dict(d23="corto")), ("D24_corto", dict(d24="corto")), ("D23_abierto_D24_corto", dict(d23="abierto", d24="corto"))):
        for q, p, m in (("D23_directa", "AN_ON", "ILIM"), ("D23_inversa", "ILIM", "AN_ON"), ("D24_directa", "PWR_EN", "ILIM"), ("D24_inversa", "ILIM", "PWR_EN")): L.append(y(f"{k}{e}__{q}", p, m, esp=esp, **kw))
print(" ".join(L))
