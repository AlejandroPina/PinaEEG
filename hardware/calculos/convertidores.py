"""Peor caso de U5 (TPS61023, 5,33 V) y U4 (TPS63802, 3,3 V) con datos de hoja de datos.

La estabilidad, el arranque y los saltos de carga están en simulacion/README.md (modelos de TI con ngspice).
Fuentes: TPS61023 SLVSF14B (6.3, 6.5, 7.4.2); TPS63802 SLVSEU9D (8.3, 10.2.2); TPS7A20 SBVS338H (5.5);
Samsung CL21A226MAQNNNE, curva 3, leída a ojo (error de unos 5 puntos). Consumo analógico SUPUESTO: 10 mA.
"""
C, TOL, TEMP = 22.0, 0.80, 0.88            # uF, tolerancia -20 %, temperatura -12 %
CURVA = {3.3: 0.62, 5.33: 0.42}            # fracción que queda con tensión continua


def cef(v, n):
    return C * CURVA[v] * n, C * CURVA[v] * n * TOL * TEMP


print("Condensadores de salida (uF)")
for nombre, v, n, minimo in (("U5: C18", 5.33, 1, 4), ("U4: C15+C16", 3.3, 2, 7)):
    t, p = cef(v, n)
    print(f"  {nombre}: típico {t:.1f}, peor caso {p:.1f}; mínimo exigido {minimo}:", "cumple" if p >= minimo else "NO CUMPLE")


def salida(r1, r2):
    k, tol = 1 + r1 / r2, 0.001
    kmin, kmax = 1 + r1 * (1 - tol) / (r2 * (1 + tol)), 1 + r1 * (1 + tol) / (r2 * (1 - tol))
    print(f"  {r1}k/{r2}k: PWM {kmin*.580:.2f} a {kmax*.610:.2f} V; poca carga {kmin*.585:.2f} / {k*.601:.2f} / {kmax*.616:.2f} V")


print("Tensión de U5 (mín / típ / máx). 616 mV en poca carga es SUPUESTO: TI no da máximo")
print("  Límites: ajuste recomendado hasta 5,5 V; protección por sobretensión desde 5,5 V")
salida(47, 5.9)
salida(47, 6.04)                           # cambio propuesto (R16), ya no se usa: el esquema v0.3 no lleva U5 elevador

print("Rizado de U5 con poca carga (10 mA), si cada ráfaga fuera de N ciclos")
VO, L, FSW, I = 5.33, 1e-6, 1e6, 0.010
for vin in (3.3, 3.7, 4.4):
    ton = (1 - vin / VO) / FSW
    ip = vin * ton / L
    q = 0.5 * ip * ip * L / (VO - vin)     # carga entregada por ciclo
    for n in (1, 4):
        dv = n * q / (cef(5.33, 1)[0] * 1e-6)
        print(f"  VSYS {vin} V, N={n}: pico {ip:.2f} A, {I/(n*q)/1e3:.0f} kHz, {dv*1e3:.0f} mVpp;"
              f" tras U6 con 75 dB {dv*1e6*10**(-75/20):.0f} uVpp; ton {ton*1e9:.0f} ns (mínimo 130)")
