"""Se puede detectar un JFET en corto con una prueba por ambas polaridades? 10k, 18k, 1M, extremos de ficha. Uso: python limitador_deteccion.py (ng.py al lado)"""
import re, subprocess, sys
from limitador import C
CASOS = ("sano", "J1", "J2"); VS = (-5.1, -1, -.3, -.05, .05, .3, 1, 5.1)
t, ref = ["deteccion"], []
for f in CASOS:
    for a, v in enumerate(VS):
        for k in range(len(C)):
            n = f"{f}_{a}_{k}"; ref.append((f, a))
            t += [f"V{n} a{n} 0 {v}", f"R{n}a a{n} b{n} 10k", f"R{n}s c{n} d{n} 18k", f"R{n}g c{n} g{n} 1meg", f"R{n}h d{n} h{n} 1meg",
                  f"J{n}2 0 g{n} d{n} m{k}" if f != "J2" else f"R{n}y d{n} 0 0.01", f"J{n}1 b{n} h{n} c{n} m{k}" if f != "J1" else f"R{n}x b{n} c{n} 0.01"]
t += [f".model m{k} njf(vto={-vp} beta={i/vp**2/1.2} lambda=0.02 is=1e-15)" for k, (i, vp) in enumerate(C)] + [".control", "op"]
t += [f"print i(V{f}_{a}_{k})" for f in CASOS for a in range(len(VS)) for k in range(len(C))] + ["quit", ".endc", ".end"]
open("det.cir", "w").write("\n".join(t)); o = subprocess.run([sys.executable, "-I", "ng.py", "det.cir"], capture_output=True, text=True, errors="replace").stdout
r = [abs(float(x))*1e6 for x in re.findall(r"i\(v\w+\) = (\S+)", o, re.I)]; assert len(r) == len(ref), o[-300:]
print("uA minimo a maximo segun el transistor;  V de prueba:", *VS)
for f in CASOS: print(f"{f:5s}", "  ".join(f"{min(q):.2f}-{max(q):.2f}" for a in range(len(VS)) for q in [[x for x, y in zip(r, ref) if y == (f, a)]]))
