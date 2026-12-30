"""Calculos de la v0.81: corte de pilas, umbrales, medidas del ESP32, frecuencia de U4, resistencias en averia y corriente por electrodo. Extremos de ficha, sin envejecimiento."""
from itertools import product
T = (.999, 1.001); U = (.99, 1.01); par = lambda *r: 1/sum(1/x for x in r)
def corte(vt, a=1, b=1, c=1, d=1, ia=0, ip=0):   # VBAT con la que UV = vt; ip > 0 entra en PWR_EN, ip < 0 sale
    r5, r6, r7, r4 = 200e3*a, 10e3*b, 88.7e3*c, 100e3*d
    return (vt/r6 + ia + vt/r5 + vt/(r7+r4) - ip*r4/(r7+r4)) / (1/r5 + 1/(r7+r4))
def rango(ips): return [corte(v, a, b, c, d, i, ip) for v in (.387, .3945, .400) for a, b, c in product(T, T, T) for d in U for i in (-25e-9, 25e-9) for ip in ips]
print("== 1. Corte por pilas agotadas")
for n, ip in (("v0.8 sin contar EN de U4", 0), ("v0.8 con 2,1 uA de EN (tipico de ficha)", 2.1e-6), ("v0.81: EN ya no esta en ese nudo", 0)): print(f"{n}: {corte(.3945, ip=ip):.3f} V")
m = rango((0, 2.1e-6)); print(f"v0.8, extremos con EN entre 0 y 2,1 uA: {min(m):.2f} a {max(m):.2f} V")
m = rango((.1e-6, -.7e-6)); print(f"v0.81, extremos con fugas de U3 y U16 (300 nA cada una) y EN de U17 (100 nA): {min(m):.2f} a {max(m):.2f} V"); c0 = min(m)
for v in (4.13, 6.6): print(f"PWR_EN encendido con VBAT {v}: {(v/100e3 + .4*v/4.225/88.7e3)/(1/100e3+1/88.7e3):.2f} V (U17 necesita 1,30 como maximo)")
i = {"R4": 4.9/100e3, "R5": 4.9/209e3, "R102": 4.9/220e3, "medida": 4.9/1.41e6, "U3+U16": 26e-6, "U17": 2.3e-6}; print(f"consumo ya cortado con SW1 encendido: {sum(i.values())*1e6:.0f} uA")
print("pila floja: las otras tres a X y ella a 0 V bajo carga. NiMH X=1,25: suma 3,75 (corta). Para invertirla sin cortar, las otras deben pasar de", f"{c0/3:.2f} V: imposible en NiMH bajo carga salvo recien cargadas; posible con alcalinas nuevas (1,55): {c0-4.65:.2f} V en la floja")
print("== 2. Umbrales de exceso")
o = [v*(1 + 75e3*a/par(10e3*b, 100e3*c)) for v in (.387, .396, .400, .404) for a, b in product(T, T) for c in U]; s = [v*(1 + 75e3*a/par(10e3*b, 100e3*c)) for v in (.396, .400, .404) for a, b in product(T, T) for c in U]
print(f"+3V3: salta entre {min(s):.2f} y {max(s):.2f} V (nominal {.4*(1+75/par(10,100)):.2f}); vuelve por encima de {min(o):.2f} V. Salida de U4: 3,23 a 3,43 V")
x = lambda r114, r111, vs, vt: (vs/r111 + vt/100e3)/(1/r111 + 1/100e3 + 1/r114)
print(f"autoprueba OVP_TEST (3,3 V menos 0,6 del diodo): OVP = {x(10e3,100e3,3.72,2.6):.3f} V, debe pasar de 0,404. Con R111 abierta: {x(10e3,1e12,0,2.6):.3f} V, no salta: se detecta")
print("== 3. Medidas del ESP32")
print(f"v0.8, +3V3 = 0 y AVSS = -2,5: IO6 en vacio {-2.5*100/250:.2f} V; por el diodo interno (0,6 V supuestos) {((2.5-.6)/150e3 - .6/100e3)*1e6:.1f} uA")
print(f"v0.81: D16 lo fija cerca de {-.15} V (supuesto a unos uA) con {((2.5-.15)/150e3 - .15/100e3)*1e6:.1f} uA. Minimo del ESP32: -0,3 V")
sn = lambda v, a, r=150e3, r17=100e3: (v*r + a*r17)/(r + r17)
for n, val in (("normal", sn(3.3, -2.5)), ("AVSS = 0", sn(3.3, 0)), ("R118 o R148 en corto", sn(3.3, -2.5, 75e3)), ("R118 o R148 abierta", 3.3), ("R117 abierta", -.15), ("R117 en corto", 3.3)): print(f"  IO6 {n}: {val:.2f} V")
e = [((v - (v3*r + a*100e3*q)/(r + 100e3*q))) for v in (0,) for v3 in (3.23, 3.43) for a in (0,) for r in (150e3*.999, 150e3*1.001) for q in U]
k = 100/250; print(f"  error en AVSS: ADC +-10 mV -> +-{10/k:.0f} mV; +3V3 de 3,23 a 3,43 V -> +-{100*.6/k:.0f} mV; R117 al 1 % -> +-{(sn(3.3,-2.5,r17=99e3)-sn(3.3,-2.5))/k*1e3:.0f} mV; fuga de D16 de 2 uA (maximo a 25 V) -> {2e-6*60e3/k*1e3:.0f} mV")
for n, r1, r2, v, lim in (("pilas, R10 o R149 en corto", 470, 470, 6.6, 3.6), ("+2,5 V, R115 en corto", 0, 100, 2.5, 3.6), ("3,0 V, R119 en corto", 0, 100, 3.0, 3.6)): print(f"  {n}: {v*r2/(r1+r2):.2f} V en la patilla (limite {lim})")
print("== 4. Frecuencia de U4 (ecuacion 2, ficha p. 20; tolerancia supuesta +-10 %)")
for r in (25.5, 26.1):
    f = 17293*r**-.942; q = min(((abs(a*f - b*1024), a, b) for a in range(1, 9) for b in range(1, 9))); print(f"  R14 {r}k: {f:.1f} kHz; cruce mas cercano con 1,024 MHz: {q[1]}x{f:.0f} - {q[2]}x1024 = {q[0]:.0f} kHz")
print("  a cruzar dentro de +-10 %:", ", ".join(f"{b*1024/a:.1f} kHz ({a}:{b})" for a in range(1, 9) for b in range(1, 9) if 720 < b*1024/a < 880 and __import__('math').gcd(a, b) == 1))
print("== 5. Resistencias en averia, si el ESP32 no corta")
i14 = (165-25)/167.8/(5.8-0); print(f"  U14 se protege por temperatura: {(165-25)/167.8:.2f} W disipables -> con salida cerca de 0 V y 5,8 V de pilas, {i14*1e3:.0f} mA de media")
for n, r, i_ in (("R73, INV_IN a masa, tope 620 mA (antes de calentarse)", 4.7, .62), ("R73, INV_IN a masa, media limitada por la temperatura de U14", 4.7, (165-25)/167.8/(5.8-1.3)), ("R75, VNEG_F a masa (inversor 4 a 8 ohm)", 4.7, 3.85/(4.7+4+4.7)), ("R147, entrada de U7 a masa, tope 620 mA", 4.7, .62)): print(f"  {n}: {i_*i_*r:.2f} W (0603: 0,1 W; 2512: 1 W)")
print("== 6. Corriente continua por electrodo, cuerpo de 0 ohm, resistencias al -1 %. Limites de referencia: 10 uA normal, 50 uA con una averia")
R = 149.3e3; C1 = 98.8e3; p = 2.55
def cir(ra, va, rb, vb): return abs(va-vb)/(ra+rb)*1e6
print("  Uso normal"); print(f"    entrada del ADS1299 (300 pA): 0,0003 uA; impedancia a 6 nA (+20 %): 0,007 uA")
print("  Una averia")
for n, v in (("una entrada del ADS1299 a un rail y BIAS al contrario", cir(R, p, R, -p)), ("una entrada a un rail y otras diez patillas al contrario (consecuencia del mismo chip roto)", cir(R, p, R/10, -p)), ("proteccion del electrodo en corto a masa, BIAS a tope", cir(R, p, C1, 0)),
             ("una de las tres resistencias del electrodo en corto, todo sano", 0.0003), ("firmware pide 24 uA de impedancia, +20 %, tope por tension", min(28.8, cir(R, p, R, -p))), ("firmware pide 24 uA en varios canales a la vez, vuelve por BIAS", min(28.8, cir(R, p, R/10, -p))), ("firmware pide 6 uA, +20 %", 7.2),
             ("U14 en corto, 100 us con VANA a 5,8 V: los reguladores siguen dando 2,5 V", cir(R, p, R/10, -p))): print(f"    {n}: {v:.4g} uA")
print("  Averia ya presente y no detectada mas otra")
for n, v in (("una resistencia del electrodo en corto y ADS1299 roto", cir(C1, p, R/10, -p)), ("proteccion en corto y ADS1299 roto", cir(C1, 0, R/10, -p)), ("lo mismo con 75k + 75k, como en la v0.8", cir(148.5e3/2, p, 148.5e3/10, -p)), ("regulador U6 en corto (3,96 V) y ADS1299 roto", cir(R, 3.96, R/10, -p))): print(f"    {n}: {v:.4g} uA")
