"""Limitador JFET (MMBF4117) por electrodo: corriente con averia y ruido. Uso: python limitador.py
Electrodo - Rp - JFET1 - Rs - JFET2 - ADS1299; la puerta de cada JFET va al otro lado de Rs mediante RG."""
import math, os, re, subprocess, sys, tempfile
C = [(i*1e-6, v) for i in (30, 45, 60, 75, 90) for v in (.6, .9, 1.2, 1.5, 1.8) if 70 <= 2*i/v <= 210]  # IDSS, VGS(off) y gfs de ficha
V = (5.1, 6.5, 11.6, 13.2)
ruido = lambda r, b=70: math.sqrt(4*1.38e-23*300*2*r*b + .14e-6**2*b/70)*1e6
def sim(rp, rs, rg, corto=False, kt=1.1):  # kt: +10 % de IDSS supuesto por temperatura
    t = ["limitador"]; ref = []
    for s, sg in (("p", 1), ("n", -1)):
        for a, v in enumerate(V):
            for k in range(len(C)):
                n = f"{s}{a}x{k}"; ref.append(n)
                t += [f"V{n} a{n} 0 {sg*v}", f"R{n}a a{n} b{n} {rp*.99}", f"R{n}s c{n} d{n} {rs*.99}", f"R{n}g c{n} g{n} {rg}", f"J{n}2 0 g{n} d{n} m{k}"]
                t += [f"R{n}k b{n} c{n} 0.01"] if corto else [f"R{n}h d{n} h{n} {rg}", f"J{n}1 b{n} h{n} c{n} m{k}"]
    t += [f".model m{k} njf(vto={-vp} beta={kt*i/vp**2/1.2} lambda=0.02 is=1e-15)" for k, (i, vp) in enumerate(C)]
    t += [".control", "op"] + [f"print i(V{n})" for n in ref] + ["quit", ".endc", ".end"]
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "l.cir"); open(f, "w").write("\n".join(t))
        o = subprocess.run([sys.executable, "-I", "ng.py", f], capture_output=True, text=True, errors="replace").stdout
    r = re.findall(r"i\(v[pn](\d)x\d+\) = (\S+)", o, re.I); assert len(r) == len(ref), o[-500:]
    return [round(max(abs(float(y))*1e6 for x, y in r if int(x) == a)) for a in range(4)]
if __name__ == "__main__":
    print("uA a", V, "V; ruido en uVrms, 70 Hz, electrodo + referencia + ADS1299")
    for rg in (1, 1e6):
        for rs in (18e3, 22e3, 27e3, 33e3):
            m = sorted(10e3+rs+v/i for i, v in C)
            print(f"RG {rg:.0f} Rs {rs/1e3:.0f}k: ruido {ruido(m[0]):.2f} a {ruido(m[-1]):.2f}; normal {sim(10e3, rs, rg)}; un JFET en corto {sim(10e3, rs, rg, True)}")
    print("150k:", round(ruido(150e3), 2), "; 110k:", round(ruido(110e3), 2), "; 2,2k:", round(ruido(2200), 2))
