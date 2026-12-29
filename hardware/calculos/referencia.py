"""Seguidor de tensión en la referencia: rechazo de 50 Hz, mezcla entre canales, ruido, BIAS y estabilidad.

Modelo lineal con datos típicos de ficha, sin medir. Ocho canales monopolares: electrodo k en INkN y REF en SRB2 (INkP).
Hipótesis: 20 pF por entrada del ADS1299 (+-20 %), 3 pF de pista (+-1), 47 pF entre INkN e INkP (+-5 %),
50 pF de cable por electrodo hacia la masa del equipo (+-30 %) y resistencias de 150 k al 1 %.
"""
import contextlib
import inspect
import io

import numpy as np

import estabilidad_bias as eb
with contextlib.redirect_stdout(io.StringIO()):
    from proteccion_electrodos import ruido

rng = np.random.default_rng(1)
R, N = 150e3, 4000
# nombre: capacidad de entrada, su dispersion supuesta, condensador de ajuste, CMRR minimo, ruido 0,1-10 Hz rms, blanco V, blanco A
AMP = {"OPA387": (3e-12, 1e-12, 14e-12, 130, 27e-9, 8.5e-9, 70e-15), "OPA376": (13e-12, 4e-12, 4e-12, 76, 0.8e-6 / 6.6, 7.5e-9, 2e-15)}


def sistema(f, ze, amp=None, rs=220.0, cl=600e-12):
    """Tensión INkN-INkP de los 8 canales por voltio común (cm) y por voltio solo en el electrodo 0 (dif). Una muestra."""
    s = 2j * np.pi * f
    c = rng.uniform
    r = R * c(.99, 1.01, 9)
    cc, ca = 50e-12 * c(.7, 1.3, 9), 20e-12 * c(.8, 1.2, (2, 8)) + 3e-12 * c(.67, 1.33, (2, 8))
    cd = 47e-12 * c(.95, 1.05, 8)
    # tras el cable: fuente equivalente y resistencia
    k = 1 / (1 + s * ze * cc); z = ze * k + r
    Y = np.zeros((9, 9), complex); I = np.zeros((9, 2), complex)
    for i in range(8):
        Y[i, i] = 1 / z[i] + s * ca[0, i] + s * cd[i]; Y[i, 8] = -s * cd[i]
        I[i] = k[i] / z[i], (k[i] / z[i] if i == 0 else 0)
    if amp:
        ci, dci, aj, cm, *_ = AMP[amp]
        cin = ci + dci * c(-1, 1) + aj * c(.95, 1.05) + 3e-12 * c(.67, 1.33)
        g = k[8] / (1 + s * z[8] * cin) * (1 + c(-1, 1) * 10 ** (-cm / 20)) / (1 + 1j * f / 5.5e6) / (1 + s * rs * cl)
        Y[8] = 0; Y[8, 8] = 1; I[8] = g, 0
    else:
        Y[8, 8] = 1 / z[8] + s * ca[1].sum() + s * cd.sum(); Y[8, :8] = -s * cd; I[8] = k[8] / z[8], 0
    v = np.linalg.solve(Y, I); return v[:8] - v[8]


def fase(cf, amp, n=8, ri=220e3, cual=None):
    """Margen de fase de BIAS; con seguidor, la rama P ve unos 23 pF en vez de 160 pF."""
    src = inspect.getsource(eb.margen).replace("160e-12", "23e-12" if amp else "160e-12")
    e = {}; exec(src, eb.__dict__, e)
    return min(e["margen"](z, c, cu, g, n, ri, cf, rb=150e3, rs=150e3) for z, c, cu, g in cual)


def estabilidad(ro, cl, riso, gbw=5.7e6):
    f = np.logspace(3, 8, 20000); s = 2j * np.pi * f
    zl = riso + 1 / (s * cl)
    t = gbw / (1j * f) * zl / (ro + zl) / (1 + 1j * f / 2.5e7)
    c = np.where((abs(t[:-1]) >= 1) & (abs(t[1:]) < 1))[0]
    return 180 + np.degrees(np.unwrap(np.angle(t)))[c].min()


if __name__ == "__main__":
    print("Rechazo de 50 Hz sin BIAS, dB: mediana / peor 5 % de los canales")
    for nom, lo, hi in (("electrodos 2-10k", 2e3, 10e3), ("electrodos 5-50k", 5e3, 50e3)):
        for amp in (None, "OPA387", "OPA376"):
            v = np.concatenate([abs(sistema(50, rng.uniform(lo, hi, 9), amp)[:, 0]) for _ in range(N)])
            d = -20 * np.log10(v); print(f"  {nom} {str(amp):7s} {np.median(d):.0f} / {np.percentile(d, 5):.0f}")
    for f in (10, 40, 100):
        for amp in (None, "OPA387"):
            m = np.array([abs(sistema(f, rng.uniform(5e3, 5e3 + 1, 9), amp)[:, 1]) for _ in range(300)])
            print(f"Mezcla de un canal en otro a {f} Hz, {str(amp):7s}: {100*m[:, 1:].mean():.3f} %; ganancia propia {m[:, 0].mean():.4f}")
    for bw in (65.5, 100):
        base = ruido(R, bw)
        for amp, p in AMP.items():
            x = np.sqrt(p[4] ** 2 + (p[5] ** 2 + (p[6] * R) ** 2) * bw) * 1e6
            print(f"Ruido {bw} Hz: sin seguidor {base:.3f}; {amp} anade {x:.3f} -> {np.hypot(base, x):.3f} uVrms")
    for cf in (10e-9, 22e-9, 33e-9, 47e-9, 100e-9):
        ay = [20 * np.log10(1 + abs(1 / (1 / 1e6 + 2j * np.pi * 50 * cf)) * 2 * n / ri) for n, ri in ((4, 330e3), (8, 220e3))]
        print(f"BIAS {cf*1e9:.0f} nF: ayuda {ay[0]:.0f}-{ay[1]:.0f} dB; margen uso/extremo sin seguidor {fase(cf, 0, cual=eb.USO):.0f}/{fase(cf, 0, cual=eb.EXTREMO):.0f}, con {fase(cf, 1, cual=eb.USO):.0f}/{fase(cf, 1, cual=eb.EXTREMO):.0f}")
    for riso in (0.01, 47, 100, 220, 470):
        print(f"Estabilidad Riso {riso:.0f}: margen minimo {min(estabilidad(ro, cl, riso) for ro in (100, 150, 300, 600) for cl in (50e-12, 200e-12, 600e-12, 1e-9)):.0f} grados")
