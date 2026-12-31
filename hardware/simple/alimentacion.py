"""PinaEEG Simple. Modelo estático y RC ideal, Python 3 sin dependencias."""
from math import log10, pi
from itertools import product

print("C: V por pila, V total, margen inferior y superior (V)")
for cell in (1, 1.15, 1.2, 1.35, 1.5, 1.6):
    v = 4 * cell
    print(f"{cell:.2f} {v:.2f} {v-4.75:+.2f} {5.25-v:+.2f}")

print("A: margen negativo antes del LDO (V), ejemplo con fuente 3.3 V")
for ma in (7.14, 10, 15, 20):
    print(ma, [round(3.3-2.5-ma/1000*(r+9.4), 4) for r in (12, 25)])

print("B: AVDD estática, filtro de 4.7 ohm al 1%")
for ma in (0, 7.14, 10, 15, 20):
    values = [5*x-4.7*y*ma/1000 for x,y in product((.99,1.01), repeat=2)]
    print(f"{ma:g} mA: {min(values):.5f} .. {max(values):.5f} V")
    assert min(values) >= 4.75 and max(values) <= 5.25

for uf in (10, 22, 47):
    tau = 4.7*uf*1e-6
    print(f"B: C efectiva {uf} uF, fc {1/(2*pi*tau):.0f} Hz")
    for f in (50, 20000, 100000, 2100000, 2700000):
        print(f"{f} Hz: {-10*log10(1+(2*pi*f*tau)**2):.2f} dB")

print("B: carga ideal de 5 V y 10 mA, corriente de pilas en mA")
for vin in (4, 4.8, 6.4):
    print(vin, [round(50/(vin*eta),2) for eta in (.5,.7,.9)])
