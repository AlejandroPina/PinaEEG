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
# Tres zonas que solo unen los aisladores: PC (datos), cargador y lado paciente
PC = {"GND_USB", "VBUS_IN", "VBUS_USB", "CC1", "CC2", "USB_DP", "USB_DN", "ISO_3V3_1", "ISO_UDP", "ISO_UDN"}
CARGA = {"GND_CHG", "VBUS_CHG", "VCHG", "CHG_CC1", "CHG_CC2", "OPTO_A"}
err = []
missing = (PC | CARGA) - set(nets)
if missing:
    err.append(f"no existen las redes externas {missing}")
zona = lambda n: "pc" if n in PC else "carga" if n in CARGA else "paciente"
cross = {r: {zona(n) for n in s if not n.startswith("unconnected")} for r, s in part.items()}
cross = {r: z for r, z in cross.items() if len(z) > 1}
if cross != {"U2": {"pc", "paciente"}, "PS1": {"carga", "paciente"}, "U14": {"carga", "paciente"}}:
    err.append(f"barrera incorrecta: {cross}")
# Regla: con tensión en el USB de carga el equipo no funciona. U14 mira el conector; Q4 y Q5, la salida de PS1
REGLA = {"U14": "OPTO_A GND_CHG GND PWR_EN", "R100": "VBUS_CHG OPTO_A", "F2": "VBUS_CHG VCHG", "Q4": "BLK_B1 GND PWR_EN", "Q5": "BLK_B2 GND AN_ON", "R91": "SW_ON PWR_EN", "R96": "AN_EN AN_ON", "R92": "V_ISO BLK_B1", "R93": "BLK_B1 GND",
         "R94": "V_ISO BLK_B2", "R95": "BLK_B2 GND", "SW1": "VSYS SW_ON GND", "D10": "~{CHG} LED_CHG"}
for ref, ns in REGLA.items():
    for k, net in enumerate(ns.split(), 1):
        if (ref, str(k)) not in nets[net]:
            err.append(f"bloqueo de carga: {ref}.{k} debe ir a {net}")
if {r for r, _ in nets["PWR_EN"]} != {"Q4", "U14", "R91", "R14", "U4"} or {r for r, _ in nets["AN_ON"]} != {"Q5", "R96", "U5"}:
    err.append("nada mas puede encender el equipo ni la parte analogica")
if {r for r, _ in nets["VSYS"]} != {"C11", "C14", "C17", "SW1", "TP9", "U3", "U4", "U5"}:
    err.append("VSYS alimenta algo que el bloqueo no apaga")
if {r for r, _ in nets["V_ISO"]} != {"C6", "C7", "C8", "PS1", "U3", "R92", "R94", "R97"}:
    err.append("V_ISO solo debe alimentar el cargador, su LED y el bloqueo")
# Bateria: solo Q6 une el conector con VBAT; D11 protege TS y R102 descarga VBAT
BAT = {"J2": "BAT_IN BQ_TS GND", "Q6": "BAT_G VBAT BAT_IN", "R101": "BAT_G GND", "R102": "VBAT GND", "D11": "GND GND BQ_TS"}
for ref, ns in BAT.items():
    for k, net in enumerate(ns.split(), 1):
        if (ref, str(k)) not in nets[net]:
            err.append(f"bateria: {ref}.{k} debe ir a {net}")
if {r for r, _ in nets["BAT_IN"]} - {"TP24"} != {"J2", "Q6"} or {r for r, _ in nets["BAT_G"]} != {"Q6", "R101"}:
    err.append("BAT_IN solo une J2 y Q6")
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
ALIM = {"U5": "VSYS GND AN_ON SW_CT SW_QOD VANA", "U11": "GND VNEG INV_CM INV_SD INV_IN INV_CP", "U12": "GNDA VNEG_F VANA NR_N N2V5_REG",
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
if part["R10"] != {"VANA", "VBAT_SNS"} or part["R50"] != {"ESP_CS", "GND"} or part["R18"] != {"ADS_DVDD", "ADS_CLKSEL"} or ("U8", "52") not in nets["ADS_CLKSEL"]:
    err.append("medida de bateria, CS bajo al encender o CLKSEL")
if val["C77"] != "2.2u 25V":
    err.append("C77: U12 antiguo admite 2,2 uF como maximo")
if part["R19"] != {"ADS_MISO", "ESP_MISO"} or part["R20"] != {"~{ADS_DRDY}", "~{ESP_DRDY}"} or ("U9", "21") not in nets["ESP_MISO"] or ("U9", "22") not in nets["~{ESP_DRDY}"]:
    err.append("MISO y DRDY llegan al ESP32 por 220 ohm")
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
