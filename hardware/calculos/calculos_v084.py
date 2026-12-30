"""Calculos de la v0.84: electrodos con 3 x 62k frente a 51k + 49,9k + 49,9k. Red resistiva completa, ruido, filtro, rechazo de 50 Hz y BIAS. Uso: python calculos_v084.py
Los modelos de rechazo y BIAS son los de referencia.py y estabilidad_bias.py, con otra resistencia y C50 = 100 nF."""
import numpy as np, referencia as rf, estabilidad_bias as eb
NOM = {"150,8k": (51e3, 49.9e3, 49.9e3), "186k": (62e3, 62e3, 62e3)}

def red(rs, vias, propia, tol=.99):
    """Corriente (uA) por la via 0. vias: tension del lado electronico de cada una (None = proteccion en corto a masa: solo quedan dos resistencias a 0 V). propia: resistencias puenteadas en la via 0."""
    g, i = [], []
    for k, v in enumerate(vias):
        r = [x for j, x in enumerate(rs) if not (k == 0 and j in propia)]
        if v is None: r, v = [x for j, x in enumerate(rs[:2]) if not (k == 0 and j in propia)], 0
        R = sum(r)*tol; g.append(1/R); i.append(v/R)
    vb = sum(i)/sum(g); return abs((vias[0] - vb)*g[0] if vias[0] is not None else -vb*g[0])*1e6

if __name__ == "__main__":
    print("== 1. Corriente por un electrodo, uA. Cuerpo de 0 ohm, resistencias al -1 %, los demas al rail contrario")
    print("retornos: 11 = 8 activos + 2 segundos polos + REF + BIAS menos el propio; 13 con los polos 3 y 4 montados; 17 con los 16 caminos, REF y BIAS")
    for n in (11, 13, 17):
        for t, v in (("normal", 5.10), ("umbral de U18", 5.49), ("pulso x4", 5.55), ("sin U18", 6.51)):
            print(f"  {n} retornos, {t} {v}:", "; ".join(f"{k}: sana {red(r, [v]+[0]*n, ()):.1f}, una puenteada (peor) {max(red(r, [v]+[0]*n, (j,)) for j in range(3)):.1f}, dos {max(red(r, [v]+[0]*n, q) for q in ((0,1),(0,2),(1,2))):.1f}" for k, r in NOM.items()))
    print("  mismo caso con la proteccion propia en corto a masa y los otros 11 a un rail (2,75 V):", "; ".join(f"{k}: {red(r, [None]+[2.75]*11, ()):.1f}, con una puenteada {max(red(r, [None]+[2.75]*11, (j,)) for j in (0, 1)):.1f}" for k, r in NOM.items()))
    print("  proteccion en corto, todo lo demas sano y BIAS a tope (2,55 V):", "; ".join(f"{k}: {red(r, [None, 2.55], ()):.1f}" for k, r in NOM.items()))
    print("  tension que da 50 uA con una puenteada:", "; ".join(f"{k}: " + ", ".join(f"{50/max(red(r, [1]+[0]*n, (j,)) for j in range(3)):.2f} V con {n}" for n in (11, 13, 17)) for k, r in NOM.items()))
    print("  retorno externo (electrodo a masa ajena, ADS roto a 2,75 V):", "; ".join(f"{k}: {2.75/(sum(r)*.99)*1e6:.1f}, una puenteada {2.75/((sum(r)-max(r))*.99)*1e6:.1f}" for k, r in NOM.items()))
    print("== 2. Continua y fugas")
    for k, r in NOM.items(): print(f"  {k}: fuga del protector de 10 nA (maximo) desplaza {10e-9*(r[0]+r[1])*1e3:.2f} mV; entrada del ADS1299 de 300 pA, {300e-12*sum(r)*1e3:.3f} mV; impedancia con 6 nA: el equipo suma {2*sum(r)/1e3:.0f} kohm en el bucle")
    print("== 3. Ruido eficaz a 25 C, uV")
    for bw in (40, 70, 100):
        q = []
        for k, r in NOM.items():
            R = sum(r); th = np.sqrt(4*1.38e-23*298*2*R*bw)*1e6; sg = np.sqrt((27e-9)**2 + ((8.5e-9)**2 + (70e-15*R)**2)*bw)*1e6; ads = .14*np.sqrt(bw/70)
            q.append(f"{k}: resistencias {th:.3f}, con ADS1299 y U13 {np.sqrt(th**2+ads**2+sg**2):.3f}")
        print(f"  {bw} Hz:", "; ".join(q))
    print("  REF es comun: con todos los canales, la mitad de la potencia termica (la de REF) aparece igual en los 8. La media comun la quita; un canal suelto, no.")
    print("== 4. Filtro diferencial de cada canal (47 pF + 23 pF de entrada y pista):", "; ".join(f"{k}: {1/(2*np.pi*2*sum(r)*(47e-12+11.5e-12))/1e3:.1f} kHz; atenuacion a 250 Hz {20*np.log10(abs(1/(1+2j*np.pi*250*2*sum(r)*58.5e-12))):.4f} dB" for k, r in NOM.items()))
    print("== 5. Rechazo de 50 Hz sin BIAS, dB: mediana / peor 5 %. Resistencias al 1 % en el modelo (las reales son del 0,1 %)")
    for nom, lo, hi in (("electrodos iguales 2-10k", 2e3, 10e3), ("desiguales 5-50k", 5e3, 50e3), ("muy desiguales 5-200k", 5e3, 200e3)):
        q = []
        for k, r in NOM.items():
            rf.R = sum(r); rf.rng = np.random.default_rng(1)
            d = -20*np.log10(np.concatenate([abs(rf.sistema(50, rf.rng.uniform(lo, hi, 9), "OPA387")[:, 0]) for _ in range(2500)])); q.append(f"{k}: {np.median(d):.0f} / {np.percentile(d, 5):.0f}")
        print(f"  {nom}:", "; ".join(q))
    print("== 6. Lazo de BIAS con C50 = 100 nF: margen de fase minimo, uso previsto / extremo; con seguidor de REF")
    import inspect
    src = inspect.getsource(eb.margen).replace("160e-12", "23e-12"); e = {}; exec(src, eb.__dict__, e)
    for k, r in NOM.items():
        for cf in (100e-9, 47e-9): print(f"  {k}, C50 {cf*1e9:.0f} nF:", " / ".join(f"{min(e['margen'](z, c, cu, g, 8, 220e3, cf, rb=sum(r), rs=sum(r)) for z, c, cu, g in Q):.0f}" for Q in (eb.USO, eb.EXTREMO)))
    print("  tope de BIAS: con 2,55 V de salida, corriente maxima normal", "; ".join(f"{k}: {2.55/(sum(r)*1.0+1e3)*1e6:.1f} uA -> modo comun que puede compensar" for k, r in NOM.items()))
