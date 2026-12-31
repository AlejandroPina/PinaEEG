"""B8 de la v0.87. (1) Rampa en la placa montada con parada por TP16: por que no basta. (2) D21 aislado, quitando R178, con una fuente flotante entre TP12 y TP28. Uso: python patrones_v087.py"""
import numpy as np
from scipy.optimize import brentq
from patrones_v086b import COMB, placa, mide, dio
def rampa(c, d21, vmax, vs, lim=1000):
    """Punto final de la rampa: TP12 = vmax, TP16 = vs o limite de corriente, lo que llegue antes. TP16 suelto"""
    ab = placa(c, d21=d21); n, s, i, _ = mide(ab, vmax, None, lim)
    if s > vs: n = brentq(lambda v: mide(ab, v, None, 1e9)[1] - vs, 0, vmax); n, s, i, _ = mide(ab, n, None, 1e9)
    return n, s, d21*dio(c[0], c[3])(n)
if __name__ == "__main__":
    for d in (0, 1):
        q = [mide(placa(c, d21=d), .25, None)[1] for c in COMB]; print(f"v0.86, TP12 a +0,25 V, todas las filas, D21 {'sano' if d else 'abierto'}: TP16 max {max(q):.4f} V; pasan de 0,16 V {sum(s > .16 for s in q)} de {len(q)}")
    print("(1) Rampa con parada. I(D21) real en el punto final, sin error de medida")
    for vmax in (.20, .22, .25):
        for vs in (.10, .12, .14):
            a = [rampa(c, 1, vmax, vs) for c in COMB]; b = [rampa(c, 0, vmax, vs) for c in COMB]; i = [x[2] for x in a]
            print(f"  TP12 <= {vmax:.2f}, TP16 <= {vs:.2f}: sano {min(i):5.1f} uA o mas; por debajo de 12 uA {sum(x < 12 for x in i)/len(i):5.1%}, de 30 uA {sum(x < 30 for x in i)/len(i):5.1%}; TP16 max {max(x[1] for x in a + b):.3f} V")
    print("  Inercia de TP16 con 1 mA y 200 uF: 5 mV por ms de retardo de la parada")
    print("(2) D21 aislado (R178 quitada), 1 mA entre TP12 (+) y TP28 (-)")
    v = [brentq(lambda x: dio(vf, t)(x) - 1000, 0, 1) for vf in (.28, .32, .38, .45, .60) for t in (15, 25, 35)]
    print(f"  tension de D21 sano: {min(v[:12]):.3f} a {max(v[:12]):.3f} V (Vf 0,28 a 0,45 V a 0,1 A); {max(v):.3f} V con Vf 0,60. Abierto: el tope de la fuente. En corto: menos de 0,01 V")
