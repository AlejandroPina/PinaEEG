"""Adapta los modelos PSpice de TI a ngspice. Uso: adapta.py entrada salida [n_diodos]"""
import re, sys
t = open(sys.argv[1], encoding="latin1").read().replace("\r", "")
t = re.sub(r"\n\+", " ", t)
n = {}
def sub(p, r, s, k):
    s, m = re.subn(p, r, s, flags=re.I | re.M); n[k] = m; return s
t = sub(r"V\(A\) > \{VTHRESH\}\s*\^\s*V\(B\) > \{VTHRESH\}", "((V(A) > {VTHRESH}) & (V(B) <= {VTHRESH})) | ((V(A) <= {VTHRESH}) & (V(B) > {VTHRESH}))", t, "xor")
t = sub(r"\*\s*20u,\s*1\.5u,\s*-1\.5u\)", "*20u, -1.5u, 1.5u)", t, "limit")
o, d = [], 0
for ch in t:                       # llaves anidadas -> parentesis
    if ch == "{": d += 1; o.append("{" if d == 1 else "(")
    elif ch == "}": o.append("}" if d == 1 else ")"); d -= 1
    elif ch == "\n": o.append(ch); assert d == 0
    else: o.append(ch)
t = "".join(o)
if len(sys.argv) > 3: t = sub(r"\bn=0\.01\b", "n=" + sys.argv[3], t, "n")
t = sub(r"\bDC 10A\b", "DC 10", t, "10A")
t = sub(r"^e_abm3(\s+)out 0 (value.*v\(ch\)>0\.5.*)$", r"e_abm3 outi 0 \2\nr_osc outi out 1\nc_osc out 0 100p", t, "one_shot")
print(n)
open(sys.argv[2], "w", encoding="latin1").write(t)
