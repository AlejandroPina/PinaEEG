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
# Entrada de pilas, corte y secuencia, patilla a patilla. "SOLO" = piezas que pueden tocar cada red
PILAS = {"J2": "BAT_IN GND", "F2": "BAT_IN BAT_F", "D12": "BAT_F GND", "Q6": "BAT_P BAT_P BAT_P BAT_G BAT_F BAT_F BAT_F BAT_F", "R101": "BAT_G GND", "SW1": "BAT_P VBAT SW_DIS", "R107": "SW_DIS GND", "R102": "VBAT GND",
         "U3": "PWR_EN GND UV OVP VBAT AN_ON", "R5": "VBAT UV", "R6": "UV GND", "R7": "PWR_EN UV", "R4": "VBAT PWR_EN", "C96": "UV GND", "C97": "KB KICK", "SW4": "VBAT KB", "R141": "KB GND", "U17": "VBAT GND PWR_EN PW_CT VPWR VPWR", "U16": "- GND GND OV3 VBAT PWR_EN", "R142": "+3V3 OV3", "R143": "OV3 GND", "R144": "OV3 GND", "C99": "PW_CT GND",
         "D15": "OVT OVP_TEST", "R145": "OVT OVP", "R175": "+2V5A ADS_DVDD", "C22": "ADS_DVDD GND", "D20": "GND VNEG", "D21": "D21_K VNEG_F", "R178": "D21_K GND", "R177": "VANA INV_S", "R73": "INV_S INV_IN", "U19": "IMON GND VANA INV_S +3V3", "U20": "AN_ON GND V33_M IMON_F VBAT ILIM_N", "R181": "IMON IMON_F", "R182": "IMON_F GND", "C109": "IMON_F GND", "C110": "+3V3 GND", "C111": "VBAT GND", "R179": "+3V3 V33_M", "R180": "V33_M GND", "D23": "ILIM_N AN_ON", "D24": "ILIM_N PWR_EN", "R176": "GND VNEG_F", "C77": "GND VNEG_F", "C108": "PWIN GND", "R146": "VANA NEG_EN", "R150": "NEG_EN GND", "U18": "AN_ON GND NWIN PWIN VSYS WINB", "D18": "WINB AN_ON", "D19": "WINB PWR_EN", "R171": "+2V5A PWIN", "R172": "PWIN GND", "R173": "VSYS NWIN", "R174": "NWIN -2V5A", "D17": "NWIN GND", "C74": "INV_IN GND", "R148": "N25_M -2V5A", "D16": "N25_SNS GND", "R149": "VBAT_M VBAT_SNS", "C104": "P25_SNS GND", "C105": "N25_SNS GND", "C106": "DVDD_SNS GND", "R112": "KICK GND",
         "D13": "KICK GND", "D14": "KICK_K KICK", "R113": "KICK_K UV", "R111": "VSYS OVP", "R114": "OVP GND", "R96": "AN_EN AN_ON", "R17": "AN_ON GND",
         "U4": "BK_RT - VPWR GND BK_SW BK_BST BK_SS FB_3V3", "L1": "BK_SW +3V3", "C6": "BK_BST BK_SW", "R12": "+3V3 FB_3V3", "R13": "FB_3V3 GND", "R14": "BK_RT GND", "C7": "BK_SS GND",
         "U14": "VPWR GND VPWR FB_A VSYS", "R91": "VSYS FB_A", "R92": "FB_A GND", "C98": "VSYS FB_A", "D10": "VPWR VSYS", "R10": "VBAT VBAT_M", "R11": "VBAT_SNS GND",
         "R78": "VANA VPOS_IN", "R115": "+2V5A P25_SNS", "R116": "P25_SNS GND", "R117": "+3V3 N25_SNS", "R118": "N25_SNS N25_M", "R119": "ADS_DVDD DVDD_SNS", "R120": "DVDD_SNS GND",
         "Q9": "GND VNEG_Q VNEG", "R75": "VNEG_Q VNEG_F", "Q7": "CL_G GND P2V5_REG", "Q8": "CL_B GND CL_G", "R103": "VANA CL_G", "R104": "PERM_P CL_T", "R105": "CL_T CL_B", "R106": "CL_B GND", "C94": "CL_G GND", "C95": "CL_T GND"}
for ref, ns in PILAS.items():
    for k, net in enumerate(ns.split(), 1):
        if net != "-" and (ref, str(k)) not in nets[net]:
            err.append(f"alimentacion: {ref}.{k} debe ir a {net}")
SOLO = {"BAT_IN": "J2 F2", "BAT_F": "F2 D12 Q6", "BAT_G": "Q6 R101", "BAT_P": "Q6 SW1", "SW_DIS": "SW1 R107", "VBAT": "SW1 SW4 U3 U16 U17 C12 C100 R4 R5 R10 R102 TP24 U20 C111", "VPWR": "U17 U4 U14 D10 C8 C93 TP27", "KB": "SW4 C97 R141", "OV3": "U16 R142 R143 R144",
        "N25_SNS": "U9 R117 R118 D16 C105", "N25_M": "R118 R148", "VBAT_SNS": "U9 R149 R11 C13", "VBAT_M": "R10 R149", "VNEG": "U11 C76 Q9 D20 TP11", "VNEG_Q": "Q9 R75", "VNEG_F": "U12 C77 D7 D21 R75 R176 TP12", "NEG_EN": "U12 R146 R150", "WINB": "U18 D18 D19", "INV_S": "R177 R73 U19 TP29 TP36", "INV_IN": "R73 R74 C74 U11 TP34", "IMON": "U19 R181", "IMON_F": "R181 R182 C109 U20 TP30 TP35", "V33_M": "R179 R180 U20", "ILIM_N": "U20 D23 D24 TP31", "D21_K": "D21 R178 TP28", "PWIN": "U18 R171 R172 C108", "NWIN": "U18 R173 R174 D17", "OVP_TEST": "U9 D15", "OVT": "D15 R145",
        "PWR_EN": "U3 U16 U17 R4 R7 TP25 D19 D24", "UV": "U3 R5 R6 R7 R113 C96 TP26", "KICK": "C97 R112 D13 D14", "OVP": "U3 R111 R114 R145", "AN_ON": "U3 U5 U18 U20 R96 R17 D18 D23 TP32", "AN_EN": "U9 R96 TP33",
        "VSYS": "U14 U5 D10 R91 R111 C17 C90 C98 TP9 U18 R173 C107", "CL_G": "Q7 Q8 R103 C94", "CL_T": "R104 R105 C95", "CL_B": "R105 R106 Q8"}
if ("TP37", "1") not in nets["VANA"]:
    err.append("TP37 mide R177 en VANA")
for net, rs in SOLO.items():
    if {r for r, _ in nets[net]} != set(rs.split()):
        err.append(f"{net} solo debe unir {rs}")
for i, (n_, p_) in enumerate(((15, 16), (13, 14), (11, 12), (9, 10), (7, 8), (5, 6), (3, 4), (1, 2)), 1):
    for s, pin, r in (("N", n_, 20 + i), ("P", p_, 30 + i)):
        if ("U8", str(pin)) not in nets[f"IN{i}{s}"] or (f"R{r}", "2") not in nets[f"IN{i}{s}"] or part[f"R{r}"] != {f"IN{i}{s}", f"P{i}{s}"}:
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
ALIM = {"U5": "VSYS GND AN_ON SW_CT SW_QOD VANA", "U11": "GND VNEG INV_CM INV_SD INV_IN INV_CP", "U12": "GND VNEG_F NEG_EN NR_N N2V5_REG",
        "U6": "VPOS_IN GND POS_EN NR_P P2V5_REG", "U13": "REF_BUF -2V5A REF_IN REF_BUF +2V5A",
        "Q2": "PERM_B -2V5A PERM_C", "Q3": "PERM_PB VANA PERM_P", "D6": "GND -2V5A", "D7": "N2V5_REG VNEG_F", "D8": "+2V5A GND"}
for ref, ns in ALIM.items():
    for k, net in enumerate(ns.split(), 1):
        if net != "-" and (ref, str(k)) not in nets[net]:
            err.append(f"{ref}.{k} debe ir a {net}")
# ADS1299 con alimentación bipolar (tabla de patillas y figura 78 de su ficha)
ADS = {"-2V5A": (20, 23, 25, 32, 53, 57, 58), "+2V5A": (19, 21, 22, 54, 56, 59), "GND": (31, 33, 49, 51), "ADS_DVDD": (48, 50)}
for net, ps in ADS.items():
    if any(("U8", str(k)) not in nets[net] for k in ps):
        err.append(f"patillas del ADS1299 en {net}")
if "GNDA" in nets:
    err.append("masa unica: no debe haber GNDA")
for n in ("VREFP", "VCAP1", "VCAP2", "VCAP3", "VCAP4"):
    for r, _ in nets[n]:
        if r != "U8" and part[r] != {n, "-2V5A"}:
            err.append(f"{r}: {n} se desacopla a -2V5A")
if part["R39"] != {"P_REF", "REF_IN"} or part["R90"] != {"REF_BUF", "SRB2"}:
    err.append("camino de la referencia")
for d in ("D1", "D2", "D3", "D4", "D22"):
    if any((d, k) not in nets["GND"] for k in "38"):
        err.append(f"{d}: protector a GND")
val = {x[1][1]: next(y[1] for y in x if y[0] == "value") for x in sec["components"][1:]}
# 186k repartidos: conector, 62k, 62k, protector, 62k: una en corto deja 124k. Los 16 caminos y BIAS y REF son iguales, montados o no. Ningun conector de electrodo toca otra cosa que su resistencia
if part["R40"] != {"BIASOUT", "P_BIAS"}:
    err.append("R40 limita la corriente de fallo por BIAS")
if {val[f"R{k}"] for k in (*range(21, 29), *range(31, 41), *range(121, 129), *range(131, 141), *range(151, 159), *range(161, 171))} != {"62k 0.1%"}:
    err.append("las resistencias de electrodo limitan la corriente de fallo: 62k + 62k + 62k")
ENT = {**{f"{i}N": (f"J{10+i}", f"R{120+i}") for i in range(1, 9)}, **{f"{i}P": (f"J{20+i}", f"R{130+i}") for i in range(1, 5)},
       **{f"{i}P": (f"TP{i}", f"R{130+i}") for i in range(5, 9)}, "_REF": ("J19", "R139"), "_BIAS": ("J20", "R140")}
for e, (j, r) in ENT.items():
    if {x for x, _ in nets["E" + e]} != {j, r}:
        err.append(f"E{e}: algo toca el electrodo antes de su resistencia")
    m = {"_REF": "R169", "_BIAS": "R170"}.get(e) or f"R{int(r[1:]) + 30}"
    if r[1] == "1" and (part[r] != {"E" + e, "M" + e} or part[m] != {"M" + e, "P" + e} or {x for x, _ in nets["M" + e]} != {r, m} or not any(x[0] == "D" for x, _ in nets["P" + e])):
        err.append(f"P{e}: cadena de resistencias o protector mal")
# Variantes: cada camino de electrodo se monta entero o no se monta. Un tramo o un protector de menos dejaria menos de 186k o ninguna proteccion
nomontado = {x[1][1] for x in sec["components"][1:] if any(y[0] == "property" and y[1][1] == "dnp" for y in x)}
for k in range(1, 9):
    if {f"R{b + k}" for b in (20, 120, 150)} & nomontado:
        err.append(f"canal {k}: falta una resistencia del polo activo")
if {"R39", "R40", "R139", "R140", "R169", "R170", "D1", "D2", "D3", "D4"} & nomontado:
    err.append("falta una resistencia de REF o BIAS, o un protector")
for i in range(1, 9):
    tramos = {f"R{30 + i}", f"R{130 + i}", f"R{160 + i}"}; faltan = tramos & nomontado
    if faltan and faltan != tramos:
        err.append(f"segundo polo {i}: montaje parcial, faltan {sorted(faltan)}")
    if not faltan and (prot := {x for x, _ in nets[f"P{i}P"] if x[0] == "D"}) & nomontado:
        err.append(f"segundo polo {i}: montado sin su protector {sorted(prot)}")
    if faltan and i < 5 and f"J{20 + i}" not in nomontado:
        err.append(f"segundo polo {i}: conector montado sin sus resistencias")
if part["R50"] != {"ESP_CS", "GND"} or part["R18"] != {"ADS_DVDD", "ADS_CLKSEL"} or ("U8", "52") not in nets["ADS_CLKSEL"]:
    err.append("CS bajo al encender o CLKSEL")
# Valores de los que dependen las tensiones, el corte y la seguridad: calculos en revision/respuestas_v081.md a respuestas_v087.md
for ref, v in {"R101": "100", "R107": "100", "Q6": "AO4407A", "SW4": "ARRANQUE", "R141": "100k", "R142": "75k 0.1%", "R143": "10k 0.1%", "R144": "100k", "R145": "100k", "R176": "2.2k 1%", "R73": "3.9 2W", "R177": "1 2W", "R178": "0", "U19": "INA180A1DBV", "U20": "TPS3700DDC", "R181": "66.5k 1%", "R182": "66.5k 1%", "C109": "470n", "R179": "64.9k 1%", "R180": "10k", "D23": "1N4148W", "D24": "1N4148W", "R75": "4.7 1W", "R175": "10 1W", "Q9": "AO3400A", "D20": "SS34", "D21": "B5819W", "R19": "220", "R20": "220", "C108": "1n", "C74": "22u", "R150": "100k", "D18": "1N4148W", "D19": "1N4148W", "R171": "57.6k 0.1%", "R172": "10k 0.1%", "R173": "80.6k 0.1%", "R174": "75k 0.1%", "D17": "BAT54W", "R146": "47k", "D16": "BAT54W", "C99": "10n", "D12": "SMAJ12CA", "Q7": "AO3400A", "SW1": "ENCENDIDO", "R5": "200k 0.1%", "R6": "10k 0.1%", "R7": "88.7k 0.1%", "R4": "100k", "R113": "22k", "R112": "1M", "C97": "10n", "C96": "1n",
               "R111": "100k", "R114": "10k", "R96": "10k", "R17": "100k", "R12": "31.6k 1%", "R13": "10k", "R14": "26.1k 1%", "L1": "3.3u 6A", "R91": "21k 1%", "R92": "10k", "R78": "10 2W", "C72": "22n",
               "C51": "100u 6.3V", "C56": "22u 25V", "C15": "22u 25V", "C16": "22u 25V", "R10": "470k 1%", "R149": "470k 1%", "R11": "470k 1%", "R117": "100k", "R118": "75k 0.1%", "R148": "75k 0.1%",
               "C12": "10u 25V", "C93": "10u 25V", "C95": "100n", "R103": "100k", "R104": "47k", "R105": "47k", "R106": "100k"}.items():
    if val[ref] != v:
        err.append(f"{ref} debe ser {v}")
if val["C77"] != "2.2u 25V":
    err.append("C77: U12 antiguo admite 2,2 uF como maximo")
U15 = {1: "GND", 2: "ADS_MISO", 3: "BUF_DRDY", 4: "GND", 5: "~{ADS_DRDY}", 6: "BUF_MISO", 7: "GND", 8: "+3V3"}
if any(("U15", str(k)) not in nets[v] for k, v in U15.items()) or part["R19"] != {"BUF_MISO", "ESP_MISO"} or part["R20"] != {"BUF_DRDY", "~{ESP_DRDY}"} or part["R93"] != {"ADS_MISO", "GND"} or part["R94"] != {"~{ADS_DRDY}", "GND"} \
        or any(("U9", k) not in nets[v] for k, v in (("21", "ESP_MISO"), ("22", "~{ESP_DRDY}"), ("5", "P25_SNS"), ("6", "N25_SNS"), ("7", "DVDD_SNS"), ("38", "OVP_TEST"), ("39", "VBAT_SNS"), ("10", "AN_EN"))):
    err.append("lectura del ADS1299 o medidas del ESP32")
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
# U4 debe quedar con EN al aire (admite 6 V, no la tension de pilas) y los condensadores de VCAP1 a -2V5A
if any(("U4", "2") in s for n, s in nets.items() if not n.startswith("unconnected")):
    err.append("U4.2 (EN) debe quedar sin conectar")
sys.exit("ERROR: " + "; ".join(err) if err else 0)
