"""Comprobaciones sobre la netlist exportada por KiCad. Uso: python verificar.py <netlist>"""
import sys
from collections import defaultdict
from pathlib import Path

from sexp import parse

doc = parse(Path(sys.argv[1]).read_text(encoding="utf8"))
sec = {x[0]: x for x in doc if isinstance(x, list)}
nets, part = defaultdict(set), defaultdict(set)
for x in sec["nets"][1:]:
    d = [y for y in x if isinstance(y, list)]
    name = next(y[1] for y in d if y[0] == "name").split("/")[-1]
    for y in d:
        if y[0] == "node":
            ref, pin = y[1][1], y[2][1]
            nets[name].add((ref, pin))
            part[ref].add(name)
EXT = {"GND_USB", "VBUS_IN", "VBUS_USB", "CC1", "CC2", "USB_DP", "USB_DN", "ISO_3V3_1", "ISO_UDP", "ISO_UDN"}
err = []
missing = EXT - set(nets)
if missing:
    err.append(f"no existen las redes externas {missing}")
cross = {r for r, s in part.items() if s & EXT and {n for n in s if not n.startswith("unconnected")} - EXT}
if cross != {"U2", "PS1"}:
    err.append(f"la barrera la cruzan {sorted(cross)}; solo deben U2 y PS1")
for i, (n_, p_) in enumerate(((15, 16), (13, 14), (11, 12), (9, 10), (7, 8), (5, 6), (3, 4), (1, 2)), 1):
    for s, pin, r in (("N", n_, 20 + i), ("P", p_, 30 + i)):
        if ("U8", str(pin)) not in nets[f"IN{i}{s}"] or (f"R{r}", "2") not in nets[f"IN{i}{s}"] or (f"R{r}", "1") not in nets[f"E{i}{s}"]:
            err.append(f"cadena de entrada del canal {i}{s}")
if ("U8", "18") not in nets["SRB2"] or ("J19", "1") not in nets["E_REF"]:
    err.append("referencia")
U2 = {1: "VBUS_USB", 2: "GND_USB", 3: "ISO_3V3_1", 4: "ISO_3V3_1", 5: "ISO_3V3_1", 6: "ISO_UDN", 7: "ISO_UDP", 8: "GND_USB",
      9: "GND", 10: "ISO_DDP", 11: "ISO_DDN", 12: "USB_PIN", 13: "ISO_3V3_2", 14: "ISO_3V3_2", 15: "GND", 16: "V_ISO"}
if any(("U2", str(k)) not in nets[v] for k, v in U2.items()):
    err.append("patillas del aislador USB")
if any(part[r] != s for r, s in (("R65", {"USB_DN", "ISO_UDN"}), ("R66", {"USB_DP", "ISO_UDP"}), ("R67", {"ISO_DDN", "ESP_DN"}), ("R68", {"ISO_DDP", "ESP_DP"}))):
    err.append("resistencias serie USB")
if any(("U6", str(k)) not in nets[v] for k, v in {1: "+5VA", 2: "GNDA", 3: "V5P3_F", 4: "V5P3_F"}.items()):
    err.append("patillas del regulador de 5 V")
val = {x[1][1]: next(y[1] for y in x if y[0] == "value") for x in sec["components"][1:]}
if part["R40"] != {"BIASOUT", "E_BIAS"} or val["R40"] != "120k 1%":
    err.append("R40 limita la corriente de fallo por BIAS y debe ser de 120k")
if {val[f"R{k}"] for k in (*range(21, 29), *range(31, 40))} != {"62k 0.1%"}:
    err.append("las resistencias de electrodo limitan la corriente de fallo y deben ser de 62k")
if part["Q1"] != {"~{PGOOD}", "+3V3", "USB_PIN"} or ("Q1", "2") not in nets["+3V3"] or ("Q1", "3") not in nets["USB_PIN"] or part["R71"] != {"USB_PIN", "GND"}:
    err.append("anuncio USB")
for e, s, a in ((2, 18, "SCLK"), (4, 16, "MOSI"), (6, 14, "CS"), (8, 12, "START"), (17, 3, "RST"), (15, 5, "PWDN")):
    ent, sal = [n for n in nets if ("U10", str(e)) in nets[n]], [n for n in nets if ("U10", str(s)) in nets[n]]
    if a not in ent[0] or "ESP" not in ent[0] or a not in sal[0]:
        err.append(f"bufer de {a}")
if ("U10", "20") not in nets["ADS_DVDD"] or any({"U8", "U9"} <= {r for r, _ in nets[n]} for n in nets if n.startswith(("ADS_S", "ADS_M", "~{ADS_")) and n not in ("ADS_MISO", "~{ADS_DRDY}")):
    err.append("el ESP32 no debe llegar al ADS1299 sin pasar por el bufer")
if part["C50"] != {"BIASOUT", "BIASINV"} or val["C50"] != "47n C0G":
    err.append("C50 estabiliza BIAS y debe ser de 47n")
for i in range(1, 9):
    if part[f"C{30+i}"] != {f"IN{i}N", f"IN{i}P"}:
        err.append(f"condensador diferencial del canal {i}")
print("componentes", len(part), "redes", len(nets), "cruzan la barrera", sorted(cross))
sys.exit("ERROR: " + "; ".join(err) if err else 0)
