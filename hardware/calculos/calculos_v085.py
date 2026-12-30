"""SUSTITUIDO por calculos_v086.py. Calculos de la v0.85: calentamiento de R73, R78 y U14 con averias que el hardware no corta (ESP32 parado). Uso: python calculos_v085.py
U14 (TPS7A24, ficha p. 6): limite 250 / 410 / 620 mA; caida maxima 0,25 V a 200 mA (se toma 1,25 ohm); corte termico 165 C TIPICO; 167,8 C/W en la placa JEDEC. En otra placa puede ser menos: se barre.
Regimen: si U14 llega a 165 C cicla, y su potencia media queda en (165 - Ta)/Rth. La media de corriente es esa potencia entre la caida."""
import numpy as np

def punto(vin, ilim, r, vf, rth, ta, rs=.08, vreg=3.85, rdo=1.25):
    """r: resistencia de la averia (R73 o R78) mas rs en serie; vf: tension fija al final (D20). Devuelve I media, P de r, P de U14, si cicla."""
    i = min(ilim, (vreg - vf)/(r + rs), (vin - vf)/(r + rs + rdo)); vo = vf + i*(r + rs); p = (vin - vo)*i; top = (165 - ta)/rth
    d = min(1, top/p) if p > 0 else 1
    return i, d*i*i*r, p*d, d < 1

if __name__ == "__main__":
    for nom, r, vf, rs in (("R73 (4,7), inversor en corto, D20 a 0,35 V", 4.7, .35, .38), ("R73 (4,7), INV_IN a masa", 4.7, 0, .08), ("R78 (10), VPOS_IN a masa o U6 y Q7 conduciendo", 10, 0, .08)):
        print("==", nom, "; resistencia al -5 %, U14 al limite que mas calienta")
        for rth in (167.8, 120, 80):
            f = []
            for v in (4.3, 4.8, 5.3, 5.8, 6.4):
                q = [(punto(v, il, r*k, vf, rth, ta, rs), il, k, ta) for il in (.25, .41, .62) for k in (.95, 1, 1.05) for ta in (0, 25, 50)]
                m = max(q, key=lambda z: z[0][1]); f.append(f"{v} V: {m[0][1]:.2f} W ({m[1]*1e3:.0f} mA, {'U14 cicla' if m[0][3] else 'continuo'})")
            print(f"  Rth {rth}: " + "; ".join(f))
    print("== D20: 0,62 A x 0,45 V =", round(.62*.45, 2), "W; Q9 apagado: nada")
    for r, n in ((4.7, "R73"), (10, "R78")): print(f"  {n}: cota absoluta sin temperatura: {max(min(.62, 3.93/(r*k+.08))**2*r*k for k in (.95, 1, 1.05)):.2f} W (VSYS de 3,93 V)")
    print("== Pulso del condensador de VANA al cerrarse el corto: 0,5*C*V^2 =", round(.5*(22e-6+1e-6+32e-6+10e-6)*3.93**2*1e3, 2), "mJ como maximo, repartido")
    print("== R75, VNEG_F a masa con el inversor sano (minimo 4 ohm de salida, R73 en serie):", round((3.93/(4.7*.95*2+4))**2*4.7*.95, 2), "W")
