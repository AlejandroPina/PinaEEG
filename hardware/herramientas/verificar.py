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
# Dos zonas que solo une el aislador U2: PC (USB de datos) y lado paciente (pilas)
PC = {"GND_USB", "VBUS_IN", "VBUS_USB", "CC1", "CC2", "USB_DP", "USB_DN", "ISO_3V3_1", "ISO_UDP", "ISO_UDN"}
err = []
missing = PC - set(nets)
if missing:
    err.append(f"no existen las redes externas {missing}")
zona = lambda n: "pc" if n in PC else "paciente"
cross = {r: {zona(n) for n in s if not n.startswith("unconnected")} for r, s in part.items()}
cross = {r: z for r, z in cross.items() if len(z) > 1}
if cross != {"U2": {"pc", "paciente"}}:
    err.append(f"barrera incorrecta: {cross}")
# Entrada de pilas, patilla a patilla. "solo" = piezas que pueden tocar cada red
PILAS = {"J2": "BAT_IN GND", "F2": "BAT_IN BAT_F", "D12": "BAT_F GND", "Q6": "BAT_G VBAT BAT_F", "R101": "BAT_G GND", "R102": "VBAT GND", "R107": "VBAT SW_BAT", "SW1": "SW_BAT SW_ON GND",
         "U15": "SW_ON VBAT GND VREG VREG_FB GND", "R109": "VREG VREG_FB", "R110": "VREG_FB GND", "R108": "VREG VSYS", "R91": "VSYS PWR_EN", "R14": "PWR_EN GND",
         "U4": "PWR_EN VSYS GND FB_3V3 - +3V3 BB_L2 GND BB_L1 VSYS", "R10": "SW_ON VBAT_SNS", "R11": "VBAT_SNS GND",
         "Q7": "CL_G GNDA P2V5_REG", "Q8": "CL_B GNDA CL_G", "R103": "VANA CL_G", "R104": "PERM_P CL_T", "R105": "CL_T CL_B", "R106": "CL_B GNDA", "C94": "CL_G GNDA", "C95": "CL_T GNDA", "R17": "AN_EN GND"}
for ref, ns in PILAS.items():
    for k, net in enumerate(ns.split(), 1):
        if net != "-" and (ref, str(k)) not in nets[net]:
            err.append(f"alimentacion: {ref}.{k} debe ir a {net}")
SOLO = {"BAT_IN": "J2 F2", "BAT_F": "F2 D12 Q6", "BAT_G": "Q6 R101", "VBAT": "Q6 R102 R107 C12 C93 U15", "SW_BAT": "R107 SW1", "SW_ON": "SW1 U15 R10", "VREG": "U15 R108 R109", "VREG_FB": "U15 R109 R110",
        "VSYS": "R108 C11 C14 C17 TP9 U4 U5 R91", "PWR_EN": "R91 R14 C96 U4", "AN_EN": "U9 U5 R17", "CL_G": "Q7 Q8 R103 C94", "CL_T": "R104 R105 C95", "CL_B": "R105 R106 Q8"}
for net, rs in SOLO.items():
    if {r for r, _ in nets[net]} != set(rs.split()):
        err.append(f"{net} solo debe unir {rs}")
for i, (n_, p_) in enumerate(((15, 16), (13, 14), (11, 12), (9, 10), (7, 8), (5, 6), (3, 4), (1, 2)), 1):
    for s, pin, r in (("N", n_, 20 + i), ("P", p_, 30 + i)):
        if ("U8", str(pin)) not in nets[f"IN{i}{s}"] or (f"R{r}", "2") not in nets[f"IN{i}{s}"] or part[f"R{r}"] != {f"IN{i}{s}", f"{'E' if s == 'P' and i > 4 else 'P'}{i}{s}"}:
            err.append(f"cadena de entrada del canal {i}{s}")
if ("U8", "18") not in nets["SRB2"] or ("J19", "1") not in nets["E_REF"]:
    err.append("referencia")
U2 = {1: "VBUS_USB", 2: "GND_USB", 3: "ISO_3V3_1", 4: "ISO_3V3_1", 5: "ISO_3V3_1", 6: "ISO_UDN", 7: "ISO_UDP", 8: "GND_USB",
      9: "GND", 10: "ISO_DDP", 11: "ISO_DDN", 12: "USB_PIN", 13: "+3V3", 14: "+3V3", 15: "GND", 16: "+3V3"}
if any(("U2", str(k)) not in nets[v] for k, v in U2.items()):
    err.append("patillas del aislador USB")
if any(part[r] != s for r, s in (("R65", {"USB_DN", "ISO_UDN"}), ("R66", {"USB_DP", "ISO_UDP"}), ("R67", {"ISO_DDN", "ESP_DN"}), ("R68", {"ISO_DDP", "ESP_DP"}))):
    err.append("resistencias serie USB")
# Alimentación del ADS1299: patilla a patilla según las fichas de cada pieza (diodos: 1 = cátodo)
ALIM = {"U5": "VSYS GND AN_EN SW_CT SW_QOD VANA", "U11": "GND VNEG INV_CM INV_SD INV_IN INV_CP", "U12": "GNDA VNEG_F VANA NR_N N2V5_REG",
        "U6": "VPOS_IN GNDA POS_EN NR_P P2V5_REG", "U7": "VANA GND DIG_EN - ADS_DVDD", "U13": "REF_BUF -2V5A REF_IN REF_BUF +2V5A",
        "Q2": "PERM_B -2V5A PERM_C", "Q3": "PERM_PB VANA PERM_P", "D6": "GNDA -2V5A", "D7": "N2V5_REG VNEG_F", "D8": "+2V5A GNDA", "D9": "VANA ADS_DVDD"}
for ref, ns in ALIM.items():
    for k, net in enumerate(ns.split(), 1):
        if net != "-" and (ref, str(k)) not in nets[net]:
            err.append(f"{ref}.{k} debe ir a {net}")
# ADS1299 con alimentación bipolar (tabla de patillas y figura 78 de su ficha)
ADS = {"-2V5A": (20, 23, 25, 32, 53, 57, 58), "+2V5A": (19, 21, 22, 54, 56, 59), "GND": (31, 33, 49, 51), "ADS_DVDD": (48, 50)}
for net, ps in ADS.items():
    if any(("U8", str(k)) not in nets[net] for k in ps):
        err.append(f"patillas del ADS1299 en {net}")
if any(r == "U8" for r, _ in nets["GNDA"]):
    err.append("el ADS1299 no lleva GNDA: su AVSS es -2,5 V")
for n in ("VREFP", "VCAP1", "VCAP2", "VCAP3", "VCAP4"):
    for r, _ in nets[n]:
        if r != "U8" and part[r] != {n, "-2V5A"}:
            err.append(f"{r}: {n} se desacopla a -2V5A")
if part["R39"] != {"P_REF", "REF_IN"} or part["R90"] != {"REF_BUF", "SRB2"}:
    err.append("camino de la referencia")
for d in ("D1", "D2", "D3", "D4"):
    if any((d, k) not in nets["GNDA"] for k in "38"):
        err.append(f"{d}: protector a GNDA")
val = {x[1][1]: next(y[1] for y in x if y[0] == "value") for x in sec["components"][1:]}
# 150k repartidos: conector, 75k, protector, 75k. Ningun conector de electrodo toca otra cosa que su resistencia
if part["R40"] != {"BIASOUT", "P_BIAS"}:
    err.append("R40 limita la corriente de fallo por BIAS")
if {val[f"R{k}"] for k in (*range(21, 29), *range(31, 35), 39, 40, *range(121, 129), *range(131, 135), 139, 140)} != {"75k 0.1%"} or {val[f"R{k}"] for k in range(35, 39)} != {"150k 0.1%"}:
    err.append("las resistencias de electrodo limitan la corriente de fallo: 75k + 75k")
ENT = {**{f"{i}N": (f"J{10+i}", f"R{120+i}") for i in range(1, 9)}, **{f"{i}P": (f"J{20+i}", f"R{130+i}") for i in range(1, 5)},
       **{f"{i}P": (f"TP{i}", f"R{30+i}") for i in range(5, 9)}, "_REF": ("J19", "R139"), "_BIAS": ("J20", "R140")}
for e, (j, r) in ENT.items():
    if {x for x, _ in nets["E" + e]} != {j, r}:
        err.append(f"E{e}: algo toca el electrodo antes de su resistencia")
    if r[1] == "1" and (part[r] != {"E" + e, "P" + e} or not any(x[0] == "D" for x, _ in nets["P" + e])):
        err.append(f"P{e}: falta el protector entre las dos resistencias")
if part["R50"] != {"ESP_CS", "GND"} or part["R18"] != {"ADS_DVDD", "ADS_CLKSEL"} or ("U8", "52") not in nets["ADS_CLKSEL"]:
    err.append("CS bajo al encender o CLKSEL")
# VSYS (U15, ficha TL1963A) y umbral de U4 (ficha TPS63802): valores que dan las tensiones calculadas en calculos/pilas.py
for ref, v in {"R109": "10k", "R110": "3.9k 1%", "R108": "0.1 1%", "R91": "1M 1%", "R14": "390k 1%", "R10": "1M 1%", "R11": "470k 1%", "R101": "100", "Q6": "AO3407A", "D12": "SMAJ12CA", "Q7": "AO3400A",
               "C12": "10u 25V", "C93": "10u 25V", "C95": "100n", "R103": "100k", "R104": "47k", "R105": "47k", "R106": "100k"}.items():
    if val[ref] != v:
        err.append(f"{ref} debe ser {v}")
if val["C77"] != "2.2u 25V":
    err.append("C77: U12 antiguo admite 2,2 uF como maximo")
if val["R19"] != "1k" or val["R20"] != "1k" or part["R19"] != {"ADS_MISO", "ESP_MISO"} or part["R20"] != {"~{ADS_DRDY}", "~{ESP_DRDY}"} or ("U9", "21") not in nets["ESP_MISO"] or ("U9", "22") not in nets["~{ESP_DRDY}"]:
    err.append("MISO y DRDY llegan al ESP32 por 1k")
if part["R71"] != {"+3V3", "USB_PIN"} or ("U9", "9") not in nets["USB_PIN"]:
    err.append("anuncio USB")
for e, s, a in ((2, 18, "SCLK"), (4, 16, "MOSI"), (6, 14, "CS"), (8, 12, "START"), (17, 3, "RST"), (15, 5, "PWDN")):
    ent, sal = [n for n in nets if ("U10", str(e)) in nets[n]], [n for n in nets if ("U10", str(s)) in nets[n]]
    if a not in ent[0] or "ESP" not in ent[0] or a not in sal[0]:
        err.append(f"bufer de {a}")
if ("U10", "20") not in nets["ADS_DVDD"] or any({"U8", "U9"} <= {r for r, _ in nets[n]} for n in nets if n.startswith(("ADS_S", "ADS_M", "~{ADS_"))):
    err.append("el ESP32 no debe llegar al ADS1299 sin pasar por el bufer")
if part["C50"] != {"BIASOUT", "BIASINV"} or val["C50"] != "100n C0G":
    err.append("C50 estabiliza BIAS y debe ser de 100n")
for i in range(1, 9):
    if part[f"C{30+i}"] != {f"IN{i}N", f"IN{i}P"}:
        err.append(f"condensador diferencial del canal {i}")
print("componentes", len(part), "redes", len(nets), "cruzan la barrera", sorted(cross))
sys.exit("ERROR: " + "; ".join(err) if err else 0)
