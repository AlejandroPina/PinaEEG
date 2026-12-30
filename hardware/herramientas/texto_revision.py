"""Crea revision/PinaEEG_revision_v06.md: encargo de revisión con todas las conexiones, para pegar en un chat. Uso: python texto_revision.py"""
import re
from collections import defaultdict
from pathlib import Path

HW = Path(__file__).resolve().parent.parent
t = (HW / "salidas/PinaEEG.net").read_text(encoding="utf8")
comp, dnp = {}, set()
for b in re.split(r"\(comp\s+(?=\(ref )", t[:t.index("(libparts")])[1:]:
    ref = re.search(r'\(ref "([^"]+)"', b).group(1)
    comp[ref] = re.search(r'\(value "([^"]*)"', b).group(1)
    if re.search(r'\(name "dnp"\)', b):
        dnp.add(ref)
nat = lambda r: (re.match(r"\D+", r).group(), int(re.search(r"\d+", r).group()))
val = defaultdict(list)
for r in sorted(comp, key=nat):
    val[comp[r] + (" [SIN MONTAR]" if r in dnp else "")].append(r)
redes, nc = [], []
for b in re.split(r"\(net\s+\(code", t)[1:]:
    n = re.search(r'\(name "([^"]*)"', b).group(1).split("/")[-1]
    ps = re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)(?:\s+\(pinfunction "([^"]*)"\))?', b)
    fmt = lambda r, p, f: f"{r}.{p}" + (f"({re.sub(r'_' + re.escape(p) + '$', '', f)})" if f and r[0] in "UQDJP" and re.sub(r"_?" + re.escape(p) + "$", "", f) not in ("", p) else "")
    if n.startswith("unconnected"):
        nc.append(fmt(*ps[0]))
    else:
        redes.append(f"{n}: " + ", ".join(fmt(*x) for x in sorted(ps, key=lambda x: (nat(x[0]), x[1]))))
base = (HW / "revision/encargo_v06.md").read_text(encoding="utf8")
out = base + "\n## Anexo A. Valores\n\n" + "\n".join(f"- {v}: {', '.join(r)}" for v, r in val.items())
out += "\n\n## Anexo B. Todas las conexiones\n\nFormato: red: componente.patilla(función).\n\n```text\n" + "\n".join(redes) + "\n```\n\nSin conectar a propósito: " + ", ".join(nc) + "\n"
(HW / "revision/PinaEEG_revision_v06.md").write_text(out, encoding="utf8", newline="\n")
print(len(out), "caracteres;", len(comp), "componentes;", len(redes), "redes;", len(dnp), "sin montar")
