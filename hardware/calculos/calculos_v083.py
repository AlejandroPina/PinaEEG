"""Calculos de la v0.83: vigilante, corrientes sostenidas y breves, fuga de D17, resistencias de 62k, contencion de U15 y prueba de banco. Uso: python calculos_v083.py"""
from itertools import product
from math import sqrt
r = (.999, 1.001)
up = [u*(1 + 57.6*a/(10*b)) for u, a, b in product((.396, .404), r, r)]; dn = [u - (vs - u)*75*b/(80.6*a) for u, vs, a, b in product((.387, .400), (3.73, 3.96), r, r)]
tot = max(max(up), -min(dn)) + 2.55
print(f"== 1. U18: +2,5 V corta entre {min(up):.2f} y {max(up):.2f} V; -2,5 V entre {max(dn):.2f} y {min(dn):.2f} V; AVDD - AVSS sostenido, maximo {tot:.2f} V")
for a, b, n in ((80.6, 75, "80,6k/75k"), (22, 20, "22k/20k, descartado")):
    v = (3.73*b - 2.55*a)/(a + b); print(f"  NWIN {n}: minimo normal {v:.3f} V; fuga de D17 que la baja a 0,400: {(v-.400)/(a*b/(a+b))*1e3:.1f} uA; D17 conduce {2.5/b*1e3:.0f} uA si VSYS cae a cero; AVSS con lo analogico apagado, sin contar D6: +{3.96*2.2/(2.2 + a + b):.3f} V")
def i(v, d, n): return v/((d + S/n)*.99e3)*1e6
print("== 2. Corriente por un electrodo si el ADS1299 se rompe (uA); cuerpo de 0 ohm, -1 %")
for S, c, nom in ((150.8, 99.8, "51+49,9+49,9"), (186, 124, "3 x 62")):
    for n in (11, 13):
        print(f"  {nom}, {n} retornos:", "; ".join(f"{t} {v:.2f} V: {i(v, S, n):.1f} / puenteada {i(v, c, n):.1f}" for t, v in (("normal", 5.1), ("sostenido maximo", tot), ("pulso", 5.45), ("pulso x4", 5.55), ("v0.82, U7 en corto", 6.43))))
print("  tension que da 50 uA con una puenteada, 11 y 13 retornos:", ", ".join(f"{50e-6*(99.8+150.8/n)*.99e3:.2f} V" for n in (11, 13)))
print("== 3. Ruido, 70 Hz, electrodo + referencia + ADS1299 (0,14 uV)")
for S in (150.8, 186): print(f"  {S} kohm: {sqrt(4*1.38e-23*300*2*S*1e3*70*1e12 + .14**2):.2f} uV")
print("== 4. Contencion de U15 con el ESP32 averiado (limite 50 mA por salida):", "; ".join(f"{R} ohm {v} V: {v/R*1e3:.0f} mA" for R in (47, 220) for v in (5.18, 5.75)))
p = lambda *R: 1/sum(1/x for x in R)
for v in (.45, .50): print(f"== 5. Banco, {v} V por 1 kohm: OV3 {v*p(75, 10, 100)/(1+p(75, 10, 100)):.4f} V, PWIN {v*p(57.6, 10)/(1+p(57.6, 10)):.4f} V (hace falta mas de 0,404)")
