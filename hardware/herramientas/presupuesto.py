"""Lista de montaje para JLCPCB, posiciones y presupuesto estimado de 5 placas. Precios en USD consultados el 2026-12-29."""
import csv
import zipfile
from pathlib import Path

HW = Path(__file__).resolve().parent.parent
F = HW / "fabricacion"
N = 5
leer = lambda p: list(csv.DictReader(open(p, encoding="utf8")))
piezas = {p["mpn"]: p for p in leer(HW / "herramientas/piezas.csv")}
bom = leer(HW / "salidas/BOM.csv")


def refs(t):
    r = []
    for x in t.split(","):
        if "-" in x:
            a, b = x.split("-")
            k = a.rstrip("0123456789")
            r += [f"{k}{i}" for i in range(int(a[len(k):]), int(b[len(k):]) + 1)]
        else:
            r.append(x)
    return r


lista = {}
for l in bom:
    m = l["Referencia"]
    assert m in piezas, m
    d = lista.setdefault(m, {**piezas[m], "refs": [], "huella": l["Huella"].split(":")[-1]})
    r = refs(l["Ref"])
    assert len(r) == int(l["Cantidad"]), l
    d["refs"] += r
with open(F / "BOM_JLCPCB.csv", "w", encoding="utf8", newline="") as h:
    w = csv.writer(h)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Manufacturer Part", "Proveedor"])
    for m, d in lista.items():
        w.writerow([m, ",".join(d["refs"]), d["huella"], d["lcsc"], m, d["proveedor"]])
pos = leer(F / "pos.csv")
montadas = {r for d in lista.values() for r in d["refs"]}
with open(F / "CPL_JLCPCB.csv", "w", encoding="utf8", newline="") as h:
    w = csv.writer(h)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    vistos = set()
    for p in pos:
        if p["Ref"] in montadas:
            vistos.add(p["Ref"])
            w.writerow([p["Ref"], p["PosX"] + "mm", p["PosY"] + "mm", "Top", p["Rot"]])
(F / "pos.csv").unlink()
print("en la lista y sin posición:", sorted(montadas - vistos))
with zipfile.ZipFile(F / "PinaEEG_gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for g in sorted((F / "gerbers").iterdir()):
        z.write(g, g.name)

THT = {"THM 3-0511WI": 6}
filas, tot, tht = [], 0, 0
for m, d in sorted(lista.items(), key=lambda x: -float(x[1]["precio_usd"]) * len(x[1]["refs"])):
    c = float(d["precio_usd"]) * len(d["refs"])
    tot += c
    tht += len(d["refs"]) * (3 if m.startswith("8R0036619") else THT.get(m, 0))
    filas.append((m, len(d["refs"]), float(d["precio_usd"]), c, d["proveedor"], d["stock"] or "sin confirmar"))
smd_tipos = sum(d["proveedor"] == "LCSC" for d in lista.values())
montaje = [("Preparación (una cara)", 25.56), ("Plantilla", 8.21), (f"Carga de {smd_tipos} tipos de pieza × 1,53", smd_tipos * 1.53),
           ("Soldadura SMD (unas 700 uniones × 5 × 0,0016)", 700 * N * .0016), ("Soldadura manual: mano de obra", 3.58),
           (f"Soldadura manual: {tht} uniones × 5 × 0,0164", tht * N * .0164), ("Gestión", 14.93), ("Utillaje", 16.42),
           ("Rayos X × 5", 1.64 * N), ("Almacenaje de plantilla y utillaje", 9.86), ("Recargo por placa suelta × 5", .48 * N)]
mt = sum(x for _, x in montaje)
f2 = lambda v: f"{v:,.2f}".replace(",", " ").replace(".", ",")
baja, alta = tot * N + mt + 40 + 60, tot * N * 1.1 + mt + 120 + 140
o = [f"# Presupuesto estimado: {N} placas montadas", "", "**Es una estimación, no una oferta.** Precios en dólares, sin IVA, consultados el 29-12-2026. "
     "Las piezas y las tarifas de montaje salen de páginas públicas; la placa desnuda, los envíos y los márgenes son suposiciones mías.", "",
     "| Concepto | 5 placas | Por placa |", "|---|---:|---:|",
     f"| Componentes | {f2(tot*N)} | {f2(tot)} |", f"| Montaje ([tarifas de JLCPCB](https://jlcpcb.com/help/article/pcb-assembly-price)) | {f2(mt)} | {f2(mt/N)} |",
     "| Placa desnuda de 4 capas (**supuesto**) | 40 a 120 | 8 a 24 |", "| Envíos y portes de proveedores (**supuesto**) | 60 a 140 | 12 a 28 |",
     "| Mermas y mínimos de compra (**supuesto**) | 0 a 10 % | |", f"| **Total sin IVA** | **{baja:.0f} a {alta:.0f}** | **{baja/N:.0f} a {alta/N:.0f}** |",
     f"| Total con 21 % de IVA | {baja*1.21:.0f} a {alta*1.21:.0f} | {baja*1.21/N:.0f} a {alta*1.21/N:.0f} |", "",
     "No incluye batería, caja, electrodos, cables ni aranceles.", "", "## Dónde se va el dinero", "", "| Pieza | Cant. | USD/ud. | USD/placa | Proveedor | Existencias |", "|---|---:|---:|---:|---|---:|"]
o += [f"| {m} | {q} | {f2(u)} | {f2(c)} | {p} | {s} |" for m, q, u, c, p, s in filas if c >= .5]
resto = sum(c for *_, c, _, _ in filas if c < .5)
o += [f"| Otras {sum(c < .5 for *_, c, _, _ in filas)} referencias | | | {f2(resto)} | LCSC | |", "", "## Montaje, partida a partida", "", "| Concepto | USD |", "|---|---:|"]
o += [f"| {a} | {f2(b)} |" for a, b in montaje]
o += ["", "## Qué confirmar al pedir la oferta", "",
      "- Los precios de LCSC son los que muestra su catálogo; por pocas unidades pueden subir.",
      "- El convertidor Traco y los 12 conectores no están en LCSC: el montador tendría que comprarlos fuera o recibirlos de nosotros.",
      "- Las existencias de los conectores rojo y negro vienen de un listado de DigiKey que puede estar desfasado; las de azul y verde no están confirmadas.",
      "- El lector microSD aparece en LCSC con el sufijo «(21)». Confirmar que es la misma pieza que el DM3AT-SF-PEJM5.",
      "- Del aislador ADuM4160BRIZ había 100 unidades. La alternativa con la misma huella es el ISOUSB111DWR (con R65 a R68 de 0 Ω).",
      "- Revisar la rotación de cada pieza en el visor del montador: la referencia de ángulo de KiCad y la suya no siempre coinciden."]
(F / "PRESUPUESTO.md").write_text("\n".join(o) + "\n", encoding="utf8", newline="\n")
print(f"componentes/placa {tot:.2f}  montaje {mt:.2f}  total {baja:.0f}-{alta:.0f}  por placa {baja/N:.0f}-{alta/N:.0f}; tipos {len(lista)}, THT {tht}")
