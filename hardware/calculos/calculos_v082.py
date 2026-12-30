"""Calculos de la v0.82: vigilante de +-2,5 V, EN de U12, corriente en cascada y daños si el ESP32 queda a la tension de las pilas. Uso: python calculos_v082.py"""
from itertools import product
print("== 1. EN de U12 (TPS723: maximo 5,5 V; enciende a 1,5 V; corriente hasta 2 uA hacia VNEG_F)")
for v in (3.73, 3.85, 5.8, 6.6):
    q = [(v/a - i)/(1/a + 1/b) for a, b, i in product((46.53e3, 47.47e3), (99e3, 101e3), (0, 2e-6))]; print(f"  VANA {v}: {min(q):.2f} a {max(q):.2f} V")
print("== 2. Vigilante U18 (TPS3700: 0,396 a 0,404 V al subir; 0,387 a 0,400 V al bajar; resistencias 0,1 %)")
r = (.999, 1.001); up = [u*(1 + 57.6*a/(10*b)) for u, a, b in product((.396, .404), r, r)]; print(f"  +2,5 V: corta entre {min(up):.2f} y {max(up):.2f} V (normal hasta 2,55)")
dn = [u - (vs - u)*75*b/(80.6*a) for u, vs, a, b in product((.387, .400), (3.73, 3.96), r, r)]; print(f"  -2,5 V: corta entre {max(dn):.2f} y {min(dn):.2f} V (normal hasta -2,55)")
tot = max(max(up) + 2.55, 2.55 - min(dn)); print(f"  AVDD - AVSS sostenido, peor caso: {tot:.2f} V (maximo del ADS1299: 5,5)")
print("== 3. Corriente por un electrodo, resistencias al -1 %. Retornos: 8 activos, 2 segundos polos, BIAS y REF (este, solo si U13 tambien esta roto) = 11 ademas del propio")
def i(v, dir_=150.8, n=11): return v/((dir_ + 150.8/n)*.99e3)*1e6
F = (("ADS1299 roto", 5.1), ("ADS1299 roto y una patilla a DVDD (3,06 V)", 5.61), ("U6 o U12 en corto SIN vigilante", 6.51), ("U6 o U12 en corto CON vigilante", tot))
for n, v in F: print(f"  {n}: {i(v):.1f} uA; con una resistencia ya puenteada {i(v, 99.8):.1f}; con dos puenteadas {i(v, 49.9):.1f}")
print("  con los segundos polos 3 y 4 montados (13 retornos), 5,1 V y una puenteada:", f"{i(5.1, 99.8, 13):.1f} uA")
print("== 4. ESP32 parado con sus patillas a su alimentacion averiada (V)")
for v in (5.18, 5.75, 6.22):
    print(f"  {v}: EN de U5 {v*100/110:.2f} (admite 20); OVP {((v-.6)/100 + 3.85/100)/(1/100+1/100+1/10):.2f}, corta por encima de 0,404; hacia +2,5 V por 100k {(v-2.5)/100e3*1e6:.0f} uA; hacia -2,5 V por 150k {(v+2.5)/150e3*1e6:.0f} uA; DVDD apagado {v*2.2/102.2:.2f}; U2, U10 y U15 admiten 6,5: {'si' if v < 6.5 else 'NO'}")
print("== 5. Corte de pilas con fugas en PWR_EN (R4 100k, R7 88,7k, R5 200k, R6 10k)")
def corte(u, I):   # tension de pilas a la que UV llega a u, con I amperios de fuga desde PWR_EN
    lo, hi = 3, 6
    for _ in range(60):
        V = (lo + hi)/2; g = lambda P: (V - P)/100e3 - I - (P - u)/88.7e3; P = (V/100e3 - I + u/88.7e3)/(1/100e3 + 1/88.7e3)
        x = (V - u)/200e3 + (P - u)/88.7e3 - u/10e3; lo, hi = (V, hi) if x < 0 else (lo, V)
    return V
for t, I in (("sin fugas", 0), ("U3, U16 (300 nA cada una) y EN de U17 (100 nA)", .7e-6), ("lo anterior, D19 y U18 (0,3 uA supuestos a 50 C)", 1e-6), ("si D19 fuera BAT54 (2 uA)", 2.7e-6)): print(f"  {t}: {corte(.387, I):.2f} a {corte(.400, I):.2f} V, sin tolerancia de resistencias")
