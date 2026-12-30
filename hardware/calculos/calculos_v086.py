"""Potencia de R73, R78 y U14 en averia, v0.86. Sustituye a calculos_v085.py: la corriente MEDIA es d x i (alli se daba la de conduccion), un solo extremo de VSYS (3,96 V) y la caida de U14 barrida, no extrapolada a un valor.
El corte termico de U14 (165 C) es tipico: las filas "sin contar con el" son las que mandan. Uso: python calculos_v086.py"""
def punto(vin, ilim, r, vf, rth, ta, rs, rdo, vreg=3.96, tsd=165):
    i = min(ilim, (vreg - vf)/(r + rs), (vin - vf)/(r + rs + rdo)); p = (vin - vf - i*(r + rs))*i; d = min(1, (tsd - ta)/rth/p) if rth else 1
    return dict(i=i, d=d, media=d*i, eficaz=d**.5*i, pr=d*i*i*r, p14=d*p)
if __name__ == "__main__":
    A = (("R73: inversor en corto, D20 a 0,35 V", (4.653, 4.747), .35, .38), ("R73: INV_IN a masa", (4.653, 4.747), 0, .08), ("R78: VPOS_IN a masa", (9.5, 10.5), 0, .08))
    for nom, rr, vf, rs in A:
        print("==", nom)
        for rth in (0, 167.8, 80):
            q = []
            for v in (4.3, 4.8, 5.3, 5.8, 6.4):
                m = max((punto(v, il, r, vf, rth, ta, rs, rdo) for il in (.25, .41, .62) for r in rr for ta in (0, 25, 50) for rdo in (.55, 1.25, 2.5)), key=lambda z: z["pr"])
                q.append(f"{v} V: {m['pr']:.2f} W, media {m['media']*1e3:.0f} mA, eficaz {m['eficaz']*1e3:.0f}, d {m['d']:.2f}, U14 {m['p14']:.2f} W")
            print(f"  {'sin contar con el corte termico' if not rth else f'Rth {rth}'}: " + "; ".join(q))
    print("== Margen de R73 (2 W, 1 %%): %.1f %%; llega a 2 W con %.0f mA" % ((1 - .62**2*4.747/2)*100, (2/4.747)**.5*1e3))
    print("== R78 (2 W, 5 %%), VSYS 3,96 V sin caidas: %.2f W, margen %.0f %%" % (3.96**2/9.5, (1 - 3.96**2/9.5/2)*100))
    print("== C7: registros necesarios para que el limite superior (95 %, un lado) de dP quede bajo 0,0036 uV2. Ruido blanco, 0,5-70 Hz, 120 s; potencia de 0,682 uV")
    s = .682**2/(69.5*120)**.5; print(f"  desviacion por registro {s:.4f} uV2; con 3 parejas, el limite superior sin ruido anadido seria {1.645*s*(2/3)**.5:.4f} uV2")
    for nom, z in (("aprobar el 50 % de las veces si no hay ruido anadido", 1.645), ("aprobar el 80 %", 1.645 + .842), ("aprobar los 8 canales a la vez el 80 %", 1.645 + 1.92)):
        n = 2*(s*z/.0036)**2; print(f"  {nom}: {n:.0f} parejas de 120 s, {n*4:.0f} min")
