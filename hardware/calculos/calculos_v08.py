"""Tensiones, corte, capacidades reales y corriente de fallo en electrodos de la v0.8. Extremos de ficha y de tolerancias, sin envejecimiento."""
from itertools import product
print("== Corte por pilas agotadas (U3 canal A; R5 200k, R6 10k, R7 88,7k al 0,1 %, R4 100k al 1 %)")
def umbral(vt, a, b, c, d, ia):  # VBAT con la que UV = vt, PWR_EN suelto; ia = fuga de la patilla
    r5, r6, r7, r4 = 200e3*a, 10e3*b, 88.7e3*c, 100e3*d
    return (vt/r6 + ia + vt/r5 + vt/(r7+r4)) / (1/r5 + 1/(r7+r4))
T = (.999, 1.001); c = [umbral(v, a, b, x, d, i) for v in (.387, .3945, .400) for a, b, x in product(T, T, T) for d in (.99, 1.01) for i in (-25e-9, 25e-9)]
print(f"corta a {min(c):.2f} / {umbral(.3945,1,1,1,1,0):.2f} / {max(c):.2f} V")
par = lambda a, b: a*b/(a+b)
print(f"ya cortado, rearrancaria con VBAT > {min(.396*(200e3*.999+par(10.01e3,88.8e3))/par(10.01e3,88.8e3), 99):.1f} V")
v = 4.9
i = dict(R4=v/100e3, R5=v/208e3, R102=v/220e3, medida=v/1.47e6, U3=13e-6, U14_y_U4=5e-6)
print(f"consumo cortado, con el interruptor aun encendido: {sum(i.values())*1e6:.0f} uA; con el interruptor apagado: 0 (solo la fuga de D12)")
print("== Tensiones")
f = lambda vr, a, b, t: [x*(1+a*p/(b*q)) for x in vr for p in (1-t, 1+t) for q in (1-t, 1+t)]
vs = f((1.22, 1.24, 1.26), 21, 10, .01); o = f((.387+.0055, .400, .404), 100, 10, .01); d = f((.792, .8, .808), 31.6, 10, .01)
print(f"VSYS {min(vs):.2f} / {1.24*3.1:.2f} / {max(vs):.2f} V; corte por exceso {min(o):.2f} a {max(o):.2f} V; 3,3 V: {min(d):.2f} a {max(d):.2f} V (tolerancia de Vref de U4 supuesta: 1 %)")
print(f"pilas en el corte menos caida de U14 (0,16 V a 100 mA, maximo): {min(c)-.16:.2f} V")
for n, r in (("500 kHz (v0.7 de ChatGPT)", (450, 550)), ("1200 kHz", (1000, 1350)), ("800 kHz +-10 % (v0.8)", (720, 880))):
    m = [(k, q) for k in range(1, 6) for q in (1024, 2048, 3072, 4096) if k*r[0] <= q <= k*r[1]]
    print(f"convertidor a {n}: armonicos que pueden caer sobre el muestreo del ADS1299: {m or 'ninguno hasta el 5.o'}")
print("== Condensadores (curvas de Murata leidas de sus graficas, 25 C)")
for n, cn, dv, tol, pide in (("C56 GRM32ER71E226KE15 a 4,5 V", 22, -.156, .10, 10), ("C15/C16 (dos) a 3,3 V", 44, -.06, .10, 15), ("C51 GRM31CR60J107MEA8 a 1,2 V", 100, -.095, .20, None)):
    print(f"{n}: {cn*(1+dv):.0f} uF tipicos, {cn*(1+dv)*(1-tol):.0f} con la tolerancia; ficha pide {pide or '100 uF nominales'}")
print("== Corriente continua por un electrodo (cuerpo de 0 ohm, resistencias al -1 %), uA; suma = 6 electrodos contra 6")
R = 150e3*.99; p, n = 2.55, 2.55
C = [("1 averia: un protector en corto a masa, BIAS a tope", p/(R+R/2)*1e6, None),
     ("1 averia: U14 en corto. U3 y U5 apagan lo analogico", 0, 0),
     ("ADS1299 roto en muchas patillas", (p+n)/R*1e6, (p+n)*3/R*1e6),
     ("ADS1299 roto y U6 o U12 en corto", (max(vs)+n)/R*1e6, (max(vs)+n)*3/R*1e6),
     ("ADS1299 roto y U6 y U12 en corto", (2*max(vs))/R*1e6, 2*max(vs)*3/R*1e6),
     ("ADS1299 roto, U14 en corto, falla el corte y U6 y U12 en corto; NiMH 5,8 V", 11.6/R*1e6, 34.8/R*1e6),
     ("lo mismo con alcalinas nuevas, 6,6 V", 13.2/R*1e6, 39.6/R*1e6)]
for a, b, s in C: print(f"{a}: {b:.0f}" + ("" if s is None else f"; suma {s:.0f}"))
print("== Autonomia (consumos SUPUESTOS: 110 mA a 3,3 V y 40 mA analogicos)")
ib = .110*3.3/.88/4.9 + .040; print(f"{ib*1e3:.0f} mA de pilas; con 2000 mAh al 85 %: {2000*.85/(ib*1e3):.0f} h")
print("== R78 si Q7 queda conduciendo")
print(f"modelo: 0,14 a 0,19 W. Peor cota: U6 regula hasta 1,7 V de entrada: {(max(vs)-1.7)**2/10:.2f} W. U6 en corto total, limitado por U14 (620 mA) y R78: {max(vs)**2/10:.2f} W")
