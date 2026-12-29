import sys, numpy as np
print(f"{'caso':20s} AVSS min  AVSS max  AVDD max  dif max  uA/electrodo  corte us  cortes  >5,5V us  margen -/+   final AVSS/AVDD")
for f in sys.argv[1:]:
    d = np.loadtxt(f); t = d[:, 0]; nin, vss, vdd, va, on, vpi = (d[:, k] for k in range(1, 13, 2))
    n = f[:-4]; ta = 80e-3 if n == "ligero" else 1e-6 if "inicio" in n else 20e-3
    o = on > 0.5; baja = t[1:][o[:-1] & ~o[1:]]; c = baja[baja >= ta]
    q = (t > 17e-3) & (t < 19.9e-3) & (np.abs(vss + 2.5) < .06); m1, m2 = ((vss-nin)[q].min(), (vpi-vdd)[q].min()) if q.any() else (np.nan, np.nan)
    print(f"{n:20s} {vss.min():7.2f} {vss.max():9.3f} {vdd.max():9.2f} {(vdd-vss).max():8.2f} {(vdd-vss).max()*78/5.25:10.0f}"
          f" {(c[0]-ta)*1e6 if len(c) else float('nan'):12.0f} {len(baja):6d} {(np.diff(t)[((vdd-vss)>5.5)[:-1]].sum())*1e6:9.0f}   {m1:.2f}/{m2:.2f}   {vss[-1]:.2f}/{vdd[-1]:.2f} {'ON' if o[-1] else 'off'}")
