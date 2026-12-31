"""B12 de la v0.87: el util completo sobre el circuito de casos_v087_corte.py. R73 quitada siempre. ext=True: L1 quitada (U4 aislado), +3V3 y AN_EN de fuentes externas propias, sin ESP32.
i_*: inyeccion en TP30 por 10 k, rampa de 0 a 0,60 V, se mantiene, se desconecta y al final se pulsa SW4. a_*: canal A con rampas de +3V3. c_*: carga de TP29 a masa. Voltimetros de 10 M en TP30, TP31, AN_ON y PWR_EN.
Uso: python casos_v087_b12.py ; python lanza.py 12 w_b_*.cir ; python casos_v087_b12.py w_b_*.txt ; python casos_v087_b12.py margenes"""
import sys, re, itertools, numpy as np
def margenes():
    E = lambda *a: list(itertools.product(*a)); par = lambda a, b: a*b/(a + b)
    R = E((.99, 1.01), (.99, 1.01)); baj = [v*(1 + 6.49*a/b) + s*25e-9*64.9e3*a for v in (.387, .400) for a, b in R for s in (-1, 1)]; sub = [v*(1 + 6.49*a/b) + s*25e-9*64.9e3*a for v in (.396, .404) for a, b in R for s in (-1, 1)]
    print(f"canal A, +3V3: baja entre {min(baj):.3f} y {max(baj):.3f} V; sube entre {min(sub):.3f} y {max(sub):.3f} V (con 25 nA)")
    q = [(v*(1/(10*r) + 1/(66.5*a) + 1/(66.5*b)) - im/(66.5*a))*10*r for v in (.396, .404) for r, a, b in E((.99, 1.01), (.99, 1.01), (.99, 1.01)) for im in (0, .02)]
    print(f"inyeccion: la fuente dispara entre {min(q):.3f} y {max(q):.3f} V; 0,45 V dan {(6.65*.45+.005)/8.65:.3f} V en TP30; 0,60 V dan {(6.65*.6+.005)/8.65:.3f}; tau {par(33.25,10)*.47:.2f} ms")
    for rl in (120, 110, 82, 75):
        I = []; T = []; no = 0; U = []
        for va, el, rs, g, vo, k, vt, c in E((3.74, 3.96), (.99, 1.01), (.98, 1.02), (.99, 1.01), (-1.01e-3, 1.01e-3), (.99, 1.01), (.396, .404), (.75, 1.25)):
            i = va/(rl*el + rs + .08); f = 20*g*(i*rs + vo)*.5*k; I.append(i*1e3); U.append(f*1e3)
            if f <= vt: no += 1
            else: T.append(-33.25*.47*c*np.log((f - vt)/(f - .0025)))
        print(f"TP29 con {rl} ohm 1 %: {min(I):.1f} a {max(I):.1f} mA; TP30 final {min(U):.0f} a {max(U):.0f} mV; " + ("no corta en ningun extremo" if not T else f"corta en {min(T):.0f} a {max(T):.0f} ms; extremos en que no corta: {no} de 256") + f"; resistencia hasta {3.96**2/rl:.2f} W")
if len(sys.argv) > 1 and sys.argv[1] == "margenes": margenes(); raise SystemExit
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        d = np.loadtxt(f); t = d[:, 0]; vb, pw, p3, sy, va, vs, vi, im, mf, an, il, ij = (d[:, k] for k in range(1, 24, 2)); n = f[4:-4]; A = lambda x: int(np.searchsorted(t, x)); s = lambda k: f"TP30 {mf[k]*1e3:3.0f} mV, TP31 {il[k]:.2f}, AN_ON {an[k]:.2f}, PWR_EN {pw[k]:.2f}, VSYS {sy[k]:.2f}, +3V3 {p3[k]:.2f}"
        if n[0] == "i":
            z = np.where((t > .03) & (il < .4))[0]; print(f"{n:22s} " + (f"dispara con TP30 {mf[z[0]]*1e3:.1f} mV (fuente {ij[z[0]]:.3f} V)" if len(z) else "NO dispara")); print("   en reposo          " + s(A(.029)) + "\n   inyeccion a 0,60 V " + s(A(.575)) + "\n   inyeccion quitada  " + s(A(.685)) + "\n   despues de SW4     " + s(len(t) - 1))
        elif n[0] == "a":
            on = an > 1.13; k = np.where(on[:-1] & ~on[1:] & (t[1:] > .02))[0]; m = np.where(~on[:-1] & on[1:] & (t[1:] > .02))[0]; c = np.where((p3 < 2.7) & (t > .02))[0]
            print(f"{n:22s} apaga con +3V3 {p3[k[0]] if len(k) else float('nan'):.3f} V, enciende con {p3[m[0]] if len(m) else float('nan'):.3f} V; AN_ON abajo {(t[c[0]]-t[k[0]])*1e6 if len(c) and len(k) else float('nan'):+.0f} us antes de que +3V3 cruce 2,7 V; PWR_EN final {pw[-1]:.2f}")
        else:
            k = np.where((t > .0301) & (pw < .4))[0]; print(f"{n:22s} I en R177 {(va-vs)[A(.0305)]*1e3:.1f} mA; " + (f"corta a los {(t[k[0]]-.03)*1e3:.1f} ms" if len(k) else f"no corta; TP30 final {mf[-1]*1e3:.0f} mV") + f"; PWR_EN final {pw[-1]:.2f}")
    raise SystemExit
from casos_v087_corte import w
def b(n, ext=True, iny=False, p33="0 3.3", rl=None, vth=.4, hb=.0055, af=.3945, ah=.0055, **k):
    fin = .8 if iny else .2; f = w("b_" + n, btn="0 0 5m 0 5.001m 1 8m 1 8.001m 0" + (" 700m 0 700.1m 1 703m 1 703.1m 0" if iny else ""), fin=fin, i=0, **k); t = open(f, encoding="latin1").read()
    def r(a, c):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, c)
    r("RI1 INVS INV_IN 3.9", "* R73 quitada\nRI1X INV_IN 0 1e9")
    r("(v(I1) > 0.5 ? 0.4-0.0055 : 0.4)", f"(v(I1) > 0.5 ? {vth-hb} : {vth})"); r("(v(P33)*10/74.9 < 0.394 && v(VBAT) > 1.8)", f"(v(P33)*10/74.9 < (v(M1) > 0.5 ? {af+ah} : {af}) && v(VBAT) > 1.8)")
    if ext:
        t, c = re.subn(r"^(BPK|BIN|L1|BL33) .*$", r"* \1 quitada", t, flags=re.M); assert c == 4, c
        r("RLX LX 0 1meg", f"RLX LX 0 1meg\nVX33 X33 0 PWL({p33})\nRX33 X33 P33 0.1\nBLX P33 0 I = v(P33)/3k")
    x = "RVM1 IMF 0 10meg\nRVM2 ILIM 0 10meg\nRVM3 AN_ON 0 10meg\nRVM4 PWR_EN 0 10meg\nVIJ IJ 0 PWL(" + ("0 0 30m 0 530m 0.6" if iny else "0 0") + ")\nVSJ SJ 0 PWL(0 0 29.9m 0 30m 1 580m 1 580.1m 0)\n" + ("SJ1 IJ IJ2 SJ 0 SWF\nRIJ IJ2 IMF 10k\n" if iny else "")
    if rl: x += f"VSL SL 0 PWL(0 0 30m 0 30.01m 1)\nSL1 INVS LL SL 0 SWF\nRL1 LL 0 {rl}\n"
    r(".options reltol", x + ".options reltol"); t = t.replace("v(ILIM) v(FA)", "v(ILIM) v(IJ)")
    if iny: t = re.sub(r"^\.tran .*$", ".tran 20u 0.8 0 20u uic", t, flags=re.M)
    open(f, "w", encoding="latin1").write(t); return f
L = [b("i_sano", iny=True), b("i_sano_int", iny=True, ext=False), b("i_vth396", iny=True, vth=.396, hb=.009), b("i_vth404", iny=True, vth=.404, hb=.012)]
for e, s in ((True, ""), (False, "_int")): L += [b(f"i_d23_abierto{s}", iny=True, ext=e, d23="abierto"), b(f"i_d24_abierto{s}", iny=True, ext=e, d24="abierto"), b(f"i_d23_corto{s}", iny=True, ext=e, d23="corto"), b(f"i_d24_corto{s}", iny=True, ext=e, d24="corto"), b(f"i_salida_abierta{s}", iny=True, ext=e, sal=False)]
for v in (4.6, 5.8): L += [b(f"i_sano_vb{v}", iny=True, ext=False, vb=v), b(f"i_d23_abierto_vb{v}", iny=True, ext=False, vb=v, d23="abierto"), b(f"i_d24_abierto_vb{v}", iny=True, ext=False, vb=v, d24="abierto")]
Q = "0 3.3 30m 3.3 80m 2.7 100m 2.7 150m 3.3"
L += [b("a_nom", p33=Q), b("a_min", p33=Q, af=.387, ah=.009), b("a_max", p33=Q, af=.400, ah=.004)] + [b(f"a_caida_{n}", p33=f"0 3.3 30m 3.3 {30+m}m 0", af=.387, ah=.009) for n, m in (("100us", .1), ("1ms", 1), ("10ms", 10))]
L += [b("a_fijo_2.8", p33="0 3.3 30m 3.3 31m 2.8", af=.387, ah=.009), b("a_fijo_3.2", p33="0 2.6 30m 2.6 31m 3.2", af=.392, ah=.012)]
L += [b(f"c_{r}", rl=r) for r in (120, 110, 82, 75)]
print(" ".join(L))
