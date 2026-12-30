"""Valores esperados y poder de deteccion de las pruebas de banco de la v0.85. Uso: python banco_v085.py"""
import numpy as np
from scipy.optimize import brentq
def D(v, i0, n, t): return i0*np.expm1(v/(n*8.617e-5*t))
print("== Q9 en corto: +0,10 V por 1 kohm a TP11, TP12 a 0 V. D20 deriva a masa")
for tc in (15, 25, 35):
    t = tc + 273.15; a = t/300.15
    for nom, i0 in (("tipico", 1.3e-6), ("x10", 1.3e-5), ("sin D20", 0)):
        i0 *= a**2*np.exp(.69/(8.617e-5*300.15)*(1 - 1/a)); r = []
        for rq in (1e9, 1000, 100, .03):
            v = brentq(lambda v: (.1-v)/1000 - D(v, i0, 1, t) - v/(rq + 4.7), 0, .1); r.append(f"{'sano' if rq > 1e8 else f'puente {rq} ohm'}: TP11 {v*1e3:.1f} mV, I(TP12) {v/(rq+4.7)*1e6:.1f} uA")
        print(f"  {tc} C, D20 {nom}: " + "; ".join(r))
print("== SPI: margen de nivel alto con DVDD (VOH 0,9 x DVDD, VIH de U15 2 V):", ", ".join(f"{v} V -> {(.9*v-2)*1e3:.0f} mV" for v in (2.30, 2.34, 2.35, 2.40, 2.45)))
print("  decodificacion: 4 ciclos de 2,048 MHz = 1,95 us; un byte dura", ", ".join(f"{8/f:.1f} us a {f} MHz" for f in (1, 2, 4)), "; trama de 216 bits:", ", ".join(f"{216/f:.0f} us a {f} MHz" for f in (1, 2, 4)))
print(f"  0 errores en 1e6 tramas: con 95 % de confianza, menos de {3/1e6:.0e} por trama; duracion {1e6/1000/60:.0f} min a 1000 muestras/s y {1e6/500/60:.0f} a 500")
print("== Ruido: 3 registros de 120 s, 0,5-70 Hz")
B = 69.5; T = 120; e = 1/np.sqrt(4*B*T); print(f"  error estadistico (ruido blanco): {e*100:.2f} % por registro, {e*100*np.sqrt(2/3):.2f} % en la comparacion de dos medias de 3")
for nom, s in (("entradas cortocircuitadas dentro del ADS1299", .14), ("en el conector, con las 186k", .682)):
    print(f"  {nom}, {s} uV: un +10 % esconde {s*np.sqrt(1.1**2-1):.3f} uV anadidos; una sola linea de 0,10 uV sube el total un {(np.hypot(s,.1)/s-1)*100:.0f} %; ruido por punto del espectro (Hann, 120 s) {s/np.sqrt(B)*np.sqrt(1.5/T)*1e3:.1f} nV")
