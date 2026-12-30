"""Diferencias entre dos netlists de KiCad: piezas, valores y patillas que cambian de red. Uso: python diferencias_redes.py antes.net despues.net"""
import sys
from pathlib import Path
from sexp import parse
def lee(f):
    s = {x[0]: x for x in parse(Path(f).read_text(encoding="utf8")) if isinstance(x, list)}
    v = {x[1][1]: next(y[1] for y in x if y[0] == "value") for x in s["components"][1:]}; p = {}
    for x in s["nets"][1:]:
        d = [y for y in x if isinstance(y, list)]; n = next(y[1] for y in d if y[0] == "name").split("/")[-1]
        for y in d:
            if y[0] == "node": p[y[1][1], y[2][1]] = "(sin conectar)" if n.startswith("unconnected") else n
    return v, p
(va, pa), (vb, pb) = lee(sys.argv[1]), lee(sys.argv[2])
o = lambda r: (r.rstrip("0123456789"), int("0" + "".join(c for c in r if c.isdigit())))
red = lambda p, r: ", ".join(f"{k[1]}={p[k]}" for k in sorted(p, key=lambda k: (len(k[1]), k[1])) if k[0] == r)
print("## Piezas nuevas\n"); [print(f"- {r} ({vb[r]}): {red(pb, r)}") for r in sorted(vb.keys() - va.keys(), key=o)]
print("\n## Piezas retiradas\n"); [print(f"- {r} ({va[r]})") for r in sorted(va.keys() - vb.keys(), key=o)] or print("Ninguna.")
print("\n## Valores cambiados\n"); [print(f"- {r}: {va[r]} -> {vb[r]}") for r in sorted(va.keys() & vb.keys(), key=o) if va[r] != vb[r]]
print("\n## Patillas que cambian de red\n"); [print(f"- {r}.{k}: {pa.get((r, k), '-')} -> {pb.get((r, k), '-')}") for r, k in sorted(pa.keys() | pb.keys(), key=lambda q: (o(q[0]), len(q[1]), q[1])) if r in va and r in vb and pa.get((r, k)) != pb.get((r, k))]
