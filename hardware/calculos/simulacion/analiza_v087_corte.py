"""Resultado de casos_v087_corte.py. t0 = la averia o, si es previa, el momento en que U5 empieza a dar tension."""
import sys, re, numpy as np
for f in sys.argv[1:]:
    d = np.loadtxt(f); assert d.shape[1] == 24, f; c = open(f[:-3] + "cir", encoding="latin1").read(); fin = float(re.search(r"^\.tran \S+ (\S+)", c, re.M)[1]); assert d[-1, 0] > .999*fin, f
    t = d[:, 0]; vb, pw, p3, sy, va, vs, vi, im, mf, an, il, fa = (d[:, k] for k in range(1, 24, 2)); i = (va - vs)*1e3; on = an > 1.18; ta = t[np.argmax(fa > .5)] if fa.max() > .5 else None
    t0 = t[np.argmax(va > .02)] if ta is None or ta < 1e-3 else ta; q = t > t0 + 2e-6; k = np.argmax(q & ~on & (np.arange(len(t)) > np.argmax(q & on))) if (q & ~on).any() else None
    n = int((on[1:] & ~on[:-1]).sum()); s = f"{f[2:-4]:24s} "
    if ta is None: s += f"IMF max {mf[t > 6e-3].max()*1e3:.0f} mV (umbral 400); corriente media final {i[t > fin - 5e-3].mean():.1f} mA, pico {i.max():.0f}; "
    if k:
        z = t > t[k]; sob = np.trapezoid((i > 50)*1., t); j = np.where(z & (i > 5))[0]; s += f"corta a los {(t[k]-t0)*1e3:6.2f} ms; IMF antes {np.interp(t0, t, mf)*1e3:3.0f} mV; I max {i[t >= t0].max():4.0f} mA; VSYS min {sy[(t >= t0) & (t <= t[k])].min():.2f}, +3V3 min {p3[(t >= t0) & (t <= t[k])].min():.2f}; >50 mA {sob*1e3:.1f} ms en total; I < 5 mA {((t[j[-1]] - t[k])*1e3) if len(j) else 0:.1f} ms tras cortar; "
    else: s += "NO corta; "
    if n > 2: g = t > t0 + 20e-3; s += f"media de I desde 20 ms despues {np.trapezoid(i[g], t[g])/(t[g][-1] - t[g][0]):.0f} mA; "
    print(s + f"AN_ON se enciende {n} veces; final PWR_EN {pw[-1]:.2f} AN_ON {an[-1]:.2f} VSYS {sy[-1]:.2f} VANA {va[-1]:.2f} I {i[-1]:.0f} mA")
