"""Genera el esquema KiCad de PinaEEG a partir de la lista de conexiones de este fichero.

Uso: python generar_esquema.py <carpeta symbols de KiCad>
Falla si algún pin queda sin asignar o si una red tiene un solo pin.
"""
import csv
import re
import copy
import sys
import uuid
from collections import defaultdict
from pathlib import Path

from sexp import Q, dump, parse

KISYM = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent
PROJ = "PinaEEG"
NS = uuid.UUID("6f1d3a52-0c7e-4f0e-9a51-0a1b2c3d4e5f")
VER = "20250114"


def uid(*k):
    return Q(uuid.uuid5(NS, "/".join(map(str, k))))


# ------------------------------------------------------------------ biblioteca propia
def own_symbol(name, w, left, right, desc, ds, fp=""):
    """left/right: lista de (número, nombre, tipo) o None para dejar hueco."""
    h = max(len(left), len(right)) * 2.54
    top = round(h / 2 / 1.27) * 1.27
    fx = lambda: ["effects", ["font", ["size", "1.27", "1.27"]]]
    s = ["symbol", Q(name), ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"]]
    for k, v, y, hide in (("Reference", "U", top + 2.54, 0), ("Value", name, -h + top - 2.54, 0),
                          ("Footprint", fp, 0, 1), ("Datasheet", ds, 0, 1), ("Description", desc, 0, 1)):
        e = fx()
        if hide:
            e.append(["hide", "yes"])
        s.append(["property", Q(k), Q(v), ["at", "0", f"{y:.2f}", "0"], e])
    s.append(["symbol", Q(f"{name}_0_1"),
              ["rectangle", ["start", f"{-w/2:.2f}", f"{top:.2f}"], ["end", f"{w/2:.2f}", f"{top-h:.2f}"],
               ["stroke", ["width", "0.254"], ["type", "default"]], ["fill", ["type", "background"]]]])
    unit = ["symbol", Q(f"{name}_1_1")]
    for side, pins in ((-1, left), (1, right)):
        for i, p in enumerate(pins):
            if p is None:
                continue
            num, nm, typ = p
            y = top - 1.27 - 2.54 * i
            unit.append(["pin", typ, "line",
                         ["at", f"{side*(w/2+2.54):.2f}", f"{y:.2f}", "0" if side < 0 else "180"],
                         ["length", "2.54"], ["name", Q(nm), fx()], ["number", Q(num), fx()]])
    s.append(unit)
    return s


P, PI, PO, I, OC, NCP = "passive", "power_in", "power_out", "input", "open_collector", "passive"
OWN = {}
for a in (
    ("ADuM4160BRIZ", 20.32,
     [("1", "VBUS1", PI), ("3", "V3P3V1", P), ("4", "PDEN", I), ("5", "SPU", I), ("6", "UD-", "bidirectional"),
      ("7", "UD+", "bidirectional"), ("2", "GND1", PI), ("8", "GND1", PI)],
     [("16", "VBUS2", PI), ("14", "V3P3V2", P), ("13", "SPD", I), ("12", "PIN", I), ("11", "DD-", "bidirectional"),
      ("10", "DD+", "bidirectional"), ("15", "GND2", PI), ("9", "GND2", PI)],
     "Aislador USB 2.0 full speed, 2 MOPP. Alternativa con la misma huella: ISOUSB111DWR", "https://www.analog.com/media/en/technical-documentation/data-sheets/adum4160.pdf",
     "pinabio:Texas_DW0016B_SOIC-16W_HV"),
    ("TPS3700DDC", 17.78, [("5", "VDD", PI), ("3", "INA+", I), ("4", "INB-", I), ("2", "GND", PI)], [("1", "OUTA", OC), ("6", "OUTB", OC)],
     "Comparador doble con referencia de 0,4 V. OUTA baja si INA+ < 0,4 V; OUTB baja si INB- > 0,4 V", "https://www.ti.com/lit/ds/symlink/tps3700.pdf", "Package_TO_SOT_SMD:SOT-23-6"),
    ("INA180A1DBV", 17.78, [("5", "VS", PI), ("3", "IN+", I), ("4", "IN-", I), ("2", "GND", PI)], [("1", "OUT", "output")],
     "Amplificador de medida de corriente, ganancia 20, entradas de -0,2 a 26 V, 2,7 a 5,5 V. Patillaje A", "https://www.ti.com/lit/ds/symlink/ina180.pdf", "Package_TO_SOT_SMD:SOT-23-5"),
    ("TPS62933FDRL", 17.78, [("3", "VIN", PI), ("2", "EN", I), ("1", "RT", P), ("7", "SS", P), ("4", "GND", PI)], [("6", "BST", P), ("5", "SW", PO), ("8", "FB", I)],
     "Reductor de 3 A en PWM fijo, entrada de 3,8 a 30 V", "https://www.ti.com/lit/ds/symlink/tps62933.pdf", "Package_TO_SOT_SMD:SOT-583-8"),
    ("TPS7A2401DBV", 17.78, [("1", "IN", PI), ("3", "EN", I), ("2", "GND", PI)], [("5", "OUT", PO), ("4", "FB", I)],
     "Regulador lineal ajustable de 200 mA, entrada hasta 18 V", "https://www.ti.com/lit/ds/symlink/tps7a24.pdf", "Package_TO_SOT_SMD:SOT-23-5"),
    ("TPS22810DBV", 17.78, [("1", "VIN", PI), ("3", "EN/UVLO", I), ("2", "GND", PI)], [("6", "VOUT", PO), ("5", "QOD", P), ("4", "CT", P)],
     "Interruptor de carga hasta 18 V, con rampa y descarga", "https://www.ti.com/lit/ds/symlink/tps22810.pdf", "Package_TO_SOT_SMD:SOT-23-6"),
    ("SN74LVC2G125DCU", 17.78, [("8", "VCC", PI), ("2", "1A", I), ("5", "2A", I), ("1", "1~{OE}", I), ("7", "2~{OE}", I), ("4", "GND", PI)], [("6", "1Y", "tri_state"), ("3", "2Y", "tri_state")],
     "Dos búferes de tres estados", "https://www.ti.com/lit/ds/symlink/sn74lvc2g125.pdf", "Package_SO:VSSOP-8_2.3x2mm_P0.5mm"),
    ("LM2664M6", 17.78, [("5", "V+", PI), ("4", "SD", I), ("1", "GND", PI)], [("2", "OUT", PO), ("6", "CAP+", P), ("3", "CAP-", P)],
     "Inversor de tensión por condensador, 40 mA. SD en alto = funciona", "https://www.ti.com/lit/ds/symlink/lm2664.pdf", "Package_TO_SOT_SMD:SOT-23-6"),
    ("TPS73225DBV", 17.78, [("1", "IN", PI), ("3", "EN", I), ("2", "GND", PI)], [("5", "OUT", PO), ("4", "NR", P)],
     "Regulador de 2,5 V y 250 mA", "https://www.ti.com/lit/ds/symlink/tps732.pdf", "Package_TO_SOT_SMD:SOT-23-5"),
    ("Touchproof_36619", 7.62, [("1", "E", P)], [], "Jack touchproof 1,5 mm DIN 42802, PCB, en ángulo",
     "https://catalog.p1tec.com/dash50/36619_dash50.pdf", "pinabio:Touchproof_P1_36619"),
):
    OWN[a[0]] = own_symbol(*a)
_libs = {}


def lib_symbol(libid):
    lib, name = libid.split(":")
    if lib == "pinabio":
        return copy.deepcopy(OWN[name])
    if lib not in _libs:
        _libs[lib] = {x[1]: x for x in parse((KISYM / f"{lib}.kicad_sym").read_text(encoding="utf8"))
                      if x[0] == "symbol"}
    s = copy.deepcopy(_libs[lib][name])
    ext = [x for x in s if x[0] == "extends"]
    if ext:
        base = lib_symbol(f"{lib}:{ext[0][1]}")
        mine = {x[1]: x for x in s if x[0] == "property"}
        out = []
        for x in base:
            if isinstance(x, list) and x[0] == "property" and x[1] in mine:
                x = mine[x[1]]
            elif isinstance(x, list) and x[0] == "symbol":
                x[1] = Q(name + "_" + "_".join(x[1].split("_")[-2:]))
            out.append(x)
        out[1] = Q(name)
        s = out
    return s


def lib_fp(name):
    return next((x[2] for x in lib_symbol(name) if x[0] == "property" and x[1] == "Footprint"), "")


def pins_of(sym):
    r = {}
    for u in sym:
        if u[0] == "symbol":
            for p in u:
                if p[0] == "pin":
                    g = {x[0]: x for x in p if isinstance(x, list)}
                    r[str(g["number"][1])] = (float(g["at"][1]), float(g["at"][2]), int(float(g["at"][3])), p[1])
    return r


# ------------------------------------------------------------------ diseño
class Sheet:
    def __init__(self, file, title, papel="A3"):
        self.papel = papel
        self.file, self.title, self.parts, self.texts = file, title, [], []
        self.x0 = self.y0 = self.col = self.row = 0

    def add(self, ref, lib, val, x, y, nets, rot=0, fp="", dnp=False, **f):
        self.parts.append(dict(ref=ref, lib=lib, val=val, x=round(x / 1.27) * 1.27, y=round(y / 1.27) * 1.27, rot=rot,
                               nets={str(k): v for k, v in nets.items()}, fp=fp, dnp=dnp, f=f))

    def block(self, title, x, y, cols=2):
        self.texts.append((title, max(x, 16), y))
        self.x0, self.y0, self.col, self.row, self.cols = x + 20.32, y + 10.16, 0, 0, cols

    def _cell(self):
        p = self.x0 + self.col * 48.26, self.y0 + self.row * 11.43
        self.col += 1
        if self.col >= self.cols:
            self.col, self.row = 0, self.row + 1
        return p

    def two(self, ref, val, a, b, fp=None, dnp=False, lib=None, **f):
        kind = ref.rstrip("0123456789")
        lib = lib or {"R": "Device:R", "C": "Device:C", "L": "Device:L", "FB": "Device:FerriteBead",
                      "F": "Device:Polyfuse", "D": "Device:LED"}[kind]
        fp = fp or {"R": "Resistor_SMD:R_0603_1608Metric", "C": "Capacitor_SMD:C_0603_1608Metric",
                    "FB": "Inductor_SMD:L_0603_1608Metric", "D": "LED_SMD:LED_0603_1608Metric",
                    "F": "Fuse:Fuse_1206_3216Metric"}.get(kind, "")
        x, y = self._cell()
        self.add(ref, lib, val, x, y, {1: a, 2: b}, rot=0 if kind in ("D",) else 90, fp=fp, dnp=dnp, **f)

    def flag(self, n, net):
        x, y = self._cell()
        self.add(f"#FLG{n:02d}", "power:PWR_FLAG", "PWR_FLAG", x, y, {1: net})


C10 = "Capacitor_SMD:C_0805_2012Metric"

# ---- Hoja 1: cuatro pilas AA, corte por agotamiento, 3,3 V y VSYS. El equipo no lleva cargador: las pilas se cargan fuera
def usb_c(gnd, vbus, cc1, cc2, dp, dn):
    d = {k: gnd for k in ("A1", "A12", "B1", "B12", "SH")}
    d.update({k: vbus for k in ("A4", "A9", "B4", "B9")})
    d.update({"A5": cc1, "B5": cc2, "A6": dp, "B6": dp, "A7": dn, "B7": dn, "A8": None, "B8": None})
    return d


FUSB = "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"
SOT = "Package_TO_SOT_SMD:SOT-23"
C12 = "Capacitor_SMD:C_1210_3225Metric"
SCH = dict(lib="Device:D_Schottky", fp="Diode_SMD:D_SOD-123")
DSI = dict(lib="Device:D", fp="Diode_SMD:D_SOD-123")
s1 = Sheet("alimentacion", "Pilas, corte por agotamiento, 3,3 V y VSYS", "A2")
s1.add("J2", "Connector_Generic:Conn_01x02", "4 pilas AA", 40, 45, {1: "BAT_IN", 2: "GND"},
       fp="Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical", MPN="B2B-XH-A(LF)(SN)", Nota="Portapilas 4xAA en serie (Keystone 2478). NiMH de cualquier marca. NO usar 14500 de litio")
s1.add("Q6", "Transistor_FET:IRF7404", "AO4407A", 105, 45, {1: "BAT_P", 2: "BAT_P", 3: "BAT_P", 4: "BAT_G", 5: "BAT_F", 6: "BAT_F", 7: "BAT_F", 8: "BAT_F"}, fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", MPN="AO4407A",
       Nota="Pilas al reves: no conduce. Puerta con 100 ohm para que corte a tiempo")
s1.add("SW1", "Switch:SW_SPDT", "ENCENDIDO", 170, 45, {1: "BAT_P", 2: "VBAT", 3: "SW_DIS"}, fp="pinabio:XKB_SS-12D10L5", MPN="SS-12D10L5",
       Nota="Corta TODA la corriente de las pilas. Apagado, descarga VBAT por R107")
s1.add("U3", "pinabio:TPS3700DDC", "TPS3700DDC", 245, 45, {5: "VBAT", 3: "UV", 4: "OVP", 2: "GND", 1: "PWR_EN", 6: "AN_ON"}, MPN="TPS3700DDCR",
       Nota="Canal A: corte a 4,2 V con enclavamiento; solo se rearma con SW4. Canal B: apaga U5 si VSYS pasa de 4,4 V")
s1.add("U4", "pinabio:TPS62933FDRL", "TPS62933FDRL", 340, 45, {3: "VPWR", 2: None, 1: "BK_RT", 7: "BK_SS", 4: "GND", 6: "BK_BST", 5: "BK_SW", 8: "FB_3V3"}, MPN="TPS62933FDRLR", Nota="EN al aire: se activa solo (ficha, p. 20). Lo enciende y apaga U17")
s1.add("U14", "pinabio:TPS7A2401DBV", "TPS7A2401DBV", 440, 45, {1: "VPWR", 3: "VPWR", 2: "GND", 5: "VSYS", 4: "FB_A"}, MPN="TPS7A2401DBVR")
s1.block("Entrada: fusible, picos, pilas al reves y corte total", 10, 85)
s1.two("F2", "1A PTC", "BAT_IN", "BAT_F"); s1.two("D12", "SMAJ12CA", "BAT_F", "GND", "Diode_SMD:D_SMA", lib="Device:D_TVS", Nota="Limita el pico al poner las pilas al reves")
s1.two("R101", "100", "BAT_G", "GND"); s1.two("R107", "100", "SW_DIS", "GND", Nota="Descarga VBAT en unos ms al apagar")
s1.two("C12", "10u 25V", "VBAT", "GND", C10); s1.two("C100", "100n", "VBAT", "GND", Nota="Junto a U3 y U16")
s1.two("R102", "220k", "VBAT", "GND")
s1.two("R10", "470k 1%", "VBAT", "VBAT_M", Nota="Medida de pilas: un tercio. Dos resistencias, para que una en corto no lleve las pilas al ESP32"); s1.two("R149", "470k 1%", "VBAT_M", "VBAT_SNS")
s1.two("R11", "470k 1%", "VBAT_SNS", "GND")
s1.two("C13", "100n", "VBAT_SNS", "GND"); s1.flag(10, "VBAT"); s1.flag(3, "GND")
s1.block("Corte a 4,2 V con enclavamiento (R7)", 125, 85)
s1.two("R5", "200k 0.1%", "VBAT", "UV"); s1.two("R6", "10k 0.1%", "UV", "GND")
s1.two("R7", "88.7k 0.1%", "PWR_EN", "UV", Nota="Realimentacion que enclava el corte"); s1.two("R4", "100k", "VBAT", "PWR_EN")
s1.two("C96", "1n", "UV", "GND", Nota="No subir: con 10n el corte reintenta en vez de quedarse apagado"); s1.two("C97", "10n", "KB", "KICK", Nota="Un solo impulso por pulsacion, aunque SW4 quede apretado")
s1.two("R112", "1M", "KICK", "GND"); s1.two("D13", "1N4148W", "KICK", "GND", **DSI)
s1.two("D14", "1N4148W", "KICK_K", "KICK", **DSI, Nota="Aisla el divisor tras el impulso"); s1.two("R113", "22k", "KICK_K", "UV")
s1.block("VSYS > 4,4 V (U14 averiado): apaga lo analogico", 125, 165)
s1.two("R111", "100k", "VSYS", "OVP"); s1.two("R114", "10k", "OVP", "GND")
s1.two("R96", "10k", "AN_EN", "AN_ON", Nota="Permite que U3 mande sobre el ESP32"); s1.two("R17", "100k", "AN_ON", "GND")
s1.two("D15", "1N4148W", "OVT", "OVP_TEST", **DSI, Nota="Autoprueba: el ESP32 finge un exceso y comprueba que U5 se apaga"); s1.two("R145", "100k", "OVT", "OVP")
s1.block("3,3 V digital, a 800 kHz", 260, 85)
s1.two("L1", "3.3u 6A", "BK_SW", "+3V3", "Inductor_SMD:L_Changjiang_FXL0530"); s1.two("C6", "100n", "BK_BST", "BK_SW")
s1.two("R12", "31.6k 1%", "+3V3", "FB_3V3"); s1.two("R13", "10k", "FB_3V3", "GND")
s1.two("C15", "22u 25V", "+3V3", "GND", C12); s1.two("C16", "22u 25V", "+3V3", "GND", C12)
s1.two("R14", "26.1k 1%", "BK_RT", "GND", Nota="801 kHz segun la ecuacion 2 de la ficha"); s1.two("C7", "10n", "BK_SS", "GND"); s1.flag(4, "+3V3")
s1.block("VSYS = 3,85 V, solo para lo analogico", 400, 85)
s1.two("R91", "21k 1%", "VSYS", "FB_A"); s1.two("R92", "10k", "FB_A", "GND")
s1.two("C98", "10n", "VSYS", "FB_A", Nota="Menos ruido"); s1.two("C90", "22u", "VSYS", "GND", C10)
s1.two("D10", "B5819W", "VPWR", "VSYS", **SCH, Nota="U14 no admite salida mayor que entrada")
s1.add("SW4", "Switch:SW_Push", "ARRANQUE", 60, 245, {1: "VBAT", 2: "KB"}, fp="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", MPN="TS-1187A-B-A-B",
       Nota="Arranque manual tras encender SW1 o tras un corte. Accesible desde fuera de la caja")
s1.add("U17", "pinabio:TPS22810DBV", "TPS22810DBV", 170, 245, {1: "VBAT", 3: "PWR_EN", 2: "GND", 6: "VPWR", 5: "VPWR", 4: "PW_CT"}, MPN="TPS22810DBVR", Nota="Alimenta U4 y U14. Quita la tension aunque alguno de ellos falle en corto")
s1.add("U16", "pinabio:TPS3700DDC", "TPS3700DDC", 300, 245, {5: "VBAT", 3: "GND", 4: "OV3", 2: "GND", 1: None, 6: "PWR_EN"}, MPN="TPS3700DDCR", Nota="Corta y enclava si +3V3 pasa de 3,7 V. Canal A sin uso")
s1.block("Arranque manual", 10, 275)
s1.two("R141", "100k", "KB", "GND", Nota="Descarga C97 al soltar SW4")
s1.block("Interruptor general de U4 y U14", 125, 275)
s1.two("C99", "10n", "PW_CT", "GND", Nota="Rampa de unos 4,7 V/ms"); s1.two("C93", "10u 25V", "VPWR", "GND", C10); s1.two("C8", "100n", "VPWR", "GND")
s1.block("+3V3 > 3,7 V (U4 averiado o R12 abierta): corte total", 260, 275)
s1.two("R142", "75k 0.1%", "+3V3", "OV3"); s1.two("R143", "10k 0.1%", "OV3", "GND"); s1.two("R144", "100k", "OV3", "GND", Nota="Ajusta el umbral a 3,7 V")
s1.add("TP27", "Connector:TestPoint", "VPWR", 495, 165, {1: "VPWR"}, fp="TestPoint:TestPoint_Pad_D1.5mm")
for i, net in enumerate(("VBAT", "PWR_EN", "UV")):
    s1.add(f"TP{24+i}", "Connector:TestPoint", net, 420 + 25 * i, 165, {1: net}, fp="TestPoint:TestPoint_Pad_D1.5mm")

# ---- USB de datos: el PC alimenta solo su lado del aislador; el otro lado va a los 3,3 V del equipo
s5 = Sheet("usb_datos", "USB de datos aislado")
s5.texts += [("LADO DEL PC (GND_USB)", 15, 18), ("LADO PACIENTE (GND)", 200, 18)]
s5.add("J1", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", 35, 55, usb_c("GND_USB", "VBUS_IN", "CC1", "CC2", "USB_DP", "USB_DN"),
       fp=FUSB, MPN="USB4105-GF-A", Nota="DATOS: no alimenta ni carga el equipo")
s5.add("U1", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", 100, 40,
       {1: "USB_DP", 6: "USB_DP", 3: "USB_DN", 4: "USB_DN", 2: "GND_USB", 5: "VBUS_USB"}, MPN="USBLC6-2SC6")
s5.add("U2", "pinabio:ADuM4160BRIZ", "ADuM4160BRIZ", 180, 50,
       {1: "VBUS_USB", 3: "ISO_3V3_1", 4: "ISO_3V3_1", 5: "ISO_3V3_1", 6: "ISO_UDN", 7: "ISO_UDP", 2: "GND_USB", 8: "GND_USB",
        16: "+3V3", 14: "+3V3", 13: "+3V3", 12: "USB_PIN", 11: "ISO_DDN", 10: "ISO_DDP", 15: "GND", 9: "GND"},
       MPN="ADUM4160BRIZ-RL")
s5.block("Lado del PC", 10, 105)
s5.two("F1", "1A PTC", "VBUS_IN", "VBUS_USB")
s5.two("R1", "5.1k", "CC1", "GND_USB"); s5.two("R2", "5.1k", "CC2", "GND_USB")
s5.two("C1", "4.7u 25V", "VBUS_USB", "GND_USB", C10); s5.two("C2", "1u", "VBUS_USB", "GND_USB")
s5.two("C3", "100n", "VBUS_USB", "GND_USB"); s5.two("C4", "1u", "ISO_3V3_1", "GND_USB")
s5.two("C5", "100n", "ISO_3V3_1", "GND_USB")
s5.two("R65", "24 1%", "USB_DN", "ISO_UDN"); s5.two("R66", "24 1%", "USB_DP", "ISO_UDP")
s5.flag(1, "VBUS_USB"); s5.flag(2, "GND_USB")
s5.block("Lado paciente. El ESP32 puede bajar USB_PIN para que el PC lo reconozca de nuevo", 160, 105)
s5.two("C9", "1u", "+3V3", "GND"); s5.two("C10", "100n", "+3V3", "GND")
s5.two("R67", "24 1%", "ISO_DDN", "ESP_DN"); s5.two("R68", "24 1%", "ISO_DDP", "ESP_DP")
s5.two("R71", "10k", "+3V3", "USB_PIN")

# ---- Hoja 2: alimentación del ADS1299. Orden: -2,5 V, +2,5 V, 3,0 V. Cálculo en calculos/simulacion/simple.md
s4 = Sheet("alimentacion_analogica", "Alimentación del ADS1299: -2,5 V, +2,5 V y digital", "A2")
s4.add("U5", "pinabio:TPS22810DBV", "TPS22810DBV", 60, 35, {1: "VSYS", 3: "AN_ON", 2: "GND", 6: "VANA", 5: "SW_QOD", 4: "SW_CT"}, MPN="TPS22810DBVR", Nota="Admite 18 V: aguanta las pilas si U14 falla en corto")
s4.add("U11", "pinabio:LM2664M6", "LM2664M6", 165, 35, {5: "INV_IN", 4: "INV_SD", 1: "GND", 2: "VNEG", 6: "INV_CP", 3: "INV_CM"}, MPN="LM2664M6X/NOPB")
s4.add("U12", "Regulator_Linear:TPS72325DBV", "TPS72325DBV", 265, 38, {1: "GND", 2: "VNEG_F", 3: "NEG_EN", 4: "NR_N", 5: "N2V5_REG"}, MPN="TPS72325DBVR")
s4.add("U6", "pinabio:TPS73225DBV", "TPS73225DBV", 365, 35, {1: "VPOS_IN", 3: "POS_EN", 2: "GND", 5: "P2V5_REG", 4: "NR_P"}, MPN="TPS73225DBVR")
s4.add("Q2", "Transistor_BJT:Q_NPN_BEC", "MMBT3904", 165, 160, {1: "PERM_B", 2: "-2V5A", 3: "PERM_C"}, fp="Package_TO_SOT_SMD:SOT-23", MPN="MMBT3904")
s4.add("Q3", "Transistor_BJT:Q_PNP_BEC", "MMBT3906", 205, 160, {1: "PERM_PB", 2: "VANA", 3: "PERM_P"}, fp="Package_TO_SOT_SMD:SOT-23", MPN="MMBT3906")
s4.add("J6", "Connector_Generic:Conn_01x03", "Fuente externa +-2,5 V", 290, 160, {1: "+2V5A", 2: "GND", 3: "-2V5A"},
       fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", dnp=True, Nota="Solo pruebas: retirar antes R73, R76 y R79")
s4.block("Interruptor de entrada", 10, 60)
s4.two("C17", "10u", "VSYS", "GND", C10); s4.two("C72", "22n", "SW_CT", "GND", Nota="Rampa de 2,1 V/ms")
s4.two("R72", "2.2k 1%", "VANA", "SW_QOD", Nota="Descarga lenta: evita un apagado brusco"); s4.two("C73", "1u", "VANA", "GND")
s4.block("Inversor", 110, 60)
s4.two("R177", "1 2W", "VANA", "INV_S", "Resistor_SMD:R_2512_6332Metric", Nota="Mide la corriente de U11: 40 mV con 40 mA. Pistas de medida de U19 aparte (Kelvin)"); s4.two("R73", "3.9 2W", "INV_S", "INV_IN", "Resistor_SMD:R_2512_6332Metric", Nota="Retirar para parar el inversor en pruebas. 2 W: con el inversor en corto y U14 a 620 mA disipa hasta 1,5 W"); s4.two("C74", "22u", "INV_IN", "GND", C10)
s4.two("R74", "1k", "INV_IN", "INV_SD"); s4.two("C75", "10u", "INV_CP", "INV_CM", C10)
s4.two("C76", "10u", "GND", "VNEG", C10); s4.two("R75", "4.7 1W", "VNEG_Q", "VNEG_F", "Resistor_SMD:R_2512_6332Metric"); s4.two("C77", "2.2u 25V", "GND", "VNEG_F", C10, Nota="Maximo 2,2 uF en la version antigua de U12"); s4.two("D20", "SS34", "GND", "VNEG", "Diode_SMD:D_SMA", lib="Device:D_Schottky", Nota="Respaldo de Q9 si el inversor falla en corto"); s4.two("D21", "B5819W", "D21_K", "VNEG_F", **SCH); s4.two("R178", "0", "D21_K", "GND", Nota="Puente: quitarlo aisla D21 para comprobarlo entre TP12 y TP28; montar despues"); s4.two("R176", "2.2k 1%", "GND", "VNEG_F", Nota="Descarga VNEG_F: con el inversor en corto, la fuga de Q9 no llega a +0,3 V aunque D21 este abierto")
s4.flag(5, "INV_IN"); s4.flag(6, "VNEG_F")
s4.block("-2,5 V (AVSS): el doble de condensador que +2,5 V", 210, 60)
s4.two("R146", "47k", "VANA", "NEG_EN", Nota="Con R150: EN de U12 no pasa de 4,6 V aunque VANA llegue a 6,6"); s4.two("R150", "100k", "NEG_EN", "GND"); s4.two("C78", "10n", "NR_N", "GND"); s4.two("C79", "22u", "GND", "N2V5_REG", C10)
s4.two("R76", "0", "N2V5_REG", "-2V5A", Nota="Retirar para usar J6"); s4.two("C80", "22u", "GND", "-2V5A", C10)
s4.two("R77", "2.2k 1%", "GND", "-2V5A"); s4.two("D7", "B5819W", "N2V5_REG", "VNEG_F", **SCH)
s4.two("D6", "B5819W", "GND", "-2V5A", **SCH); s4.flag(7, "-2V5A")
s4.block("+2,5 V (AVDD)", 310, 60)
s4.two("R78", "10 2W", "VANA", "VPOS_IN", "Resistor_SMD:R_2512_6332Metric", Nota="2 W: con C81 en corto, o U6 en corto y Q7 conduciendo, disipa hasta 1,6 W"); s4.two("C81", "10u", "VPOS_IN", "GND", C10)
s4.two("C82", "10n", "NR_P", "GND"); s4.two("C83", "10u", "P2V5_REG", "GND", C10)
s4.two("R79", "0", "P2V5_REG", "+2V5A", Nota="Retirar para usar J6"); s4.two("C84", "10u", "+2V5A", "GND", C10)
s4.two("R80", "2.2k 1%", "+2V5A", "GND"); s4.two("D8", "B5819W", "+2V5A", "GND", **SCH)
s4.flag(8, "VPOS_IN"); s4.flag(9, "+2V5A")
s4.block("2,5 V digital del ADS1299 y U10", 10, 185)
s4.two("R175", "10 1W", "+2V5A", "ADS_DVDD", "Resistor_SMD:R_2512_6332Metric", Nota="1 W: aguanta DVDD en corto a masa. DVDD sale de +2,5 V: sin U7, su averia en corto deja de existir. Vigilar el ruido"); s4.two("C22", "4.7u 25V", "ADS_DVDD", "GND", C10)
s4.block("Permiso: +2,5 V solo si ya hay -2,5 V", 110, 185)
s4.two("R81", "100k", "GND", "PERM_B"); s4.two("R82", "56k", "PERM_B", "-2V5A")
s4.two("R83", "47k", "PERM_C", "PERM_PB"); s4.two("R84", "100k", "VANA", "PERM_PB")
s4.two("R85", "10k", "PERM_P", "POS_EN"); s4.two("R86", "27k", "POS_EN", "GND"); s4.two("C85", "1n", "POS_EN", "GND")
s4.block("Q7 sujeta +2,5 V a masa mientras arranca -2,5 V: sin esto U6 no arranca (ficha TPS732, 6.3.2)", 10, 240)
s4.add("Q9", "Transistor_FET:Q_NMOS_GSD", "AO3400A", 60, 160, {1: "GND", 2: "VNEG_Q", 3: "VNEG"}, fp=SOT, MPN="AO3400A", Nota="Une el inversor con U12 solo si su salida es negativa: si falla en corto, corta")
s4.add("Q7", "Transistor_FET:Q_NMOS_GSD", "AO3400A", 165, 262, {1: "CL_G", 2: "GND", 3: "P2V5_REG"}, fp=SOT, MPN="AO3400A")
s4.add("Q8", "Transistor_BJT:Q_NPN_BEC", "MMBT3904", 205, 262, {1: "CL_B", 2: "GND", 3: "CL_G"}, fp=SOT, MPN="MMBT3904", Nota="Suelta Q7 unos ms despues del permiso")
s4.two("R103", "100k", "VANA", "CL_G"); s4.two("C94", "1n", "CL_G", "GND")
s4.two("R104", "47k", "PERM_P", "CL_T"); s4.two("C95", "100n", "CL_T", "GND")
s4.two("R105", "47k", "CL_T", "CL_B"); s4.two("R106", "100k", "CL_B", "GND")
s4.block("El ESP32 mide las tres tensiones y corta AN_EN si no estan bien a los 100 ms", 210, 252)
s4.two("R115", "100k", "+2V5A", "P25_SNS"); s4.two("R116", "100k", "P25_SNS", "GND")
s4.two("R117", "100k", "+3V3", "N25_SNS"); s4.two("R118", "75k 0.1%", "N25_SNS", "N25_M", Nota="0,98 V con -2,5 V; 1,98 V con 0 V"); s4.two("R148", "75k 0.1%", "N25_M", "-2V5A", Nota="Dos en serie: una en corto no lleva -2,5 V al ESP32")
s4.two("D16", "BAT54W", "N25_SNS", "GND", lib="Device:D_Schottky", fp="Diode_SMD:D_SOD-123", Nota="Con +3V3 a cero, IO6 bajaria a -1 V")
s4.two("R119", "100k", "ADS_DVDD", "DVDD_SNS"); s4.two("R120", "100k", "DVDD_SNS", "GND")
for c, net in (("C104", "P25_SNS"), ("C105", "N25_SNS"), ("C106", "DVDD_SNS")):
    s4.two(c, "100n", net, "GND", Nota="El error del ADC del ESP32 se especifica con 100 nF")
s4.flag(11, "ADS_DVDD");
s4.add("U18", "pinabio:TPS3700DDC", "TPS3700DDC", 460, 35, {5: "VSYS", 3: "NWIN", 4: "PWIN", 2: "GND", 1: "AN_ON", 6: "WINB"}, MPN="TPS3700DDCR", Nota="U6 en corto: apaga todo y enclava. U12 en corto: apaga lo analogico. El ADS1299 admite 5,5 V entre AVDD y AVSS")
s4.block("Corte si +2,5 V pasa de 2,7 V o -2,5 V baja de -2,8 V", 410, 60)
s4.two("R171", "57.6k 0.1%", "+2V5A", "PWIN"); s4.two("R172", "10k 0.1%", "PWIN", "GND")
s4.two("R173", "80.6k 0.1%", "VSYS", "NWIN", Nota="No bajar: con lo analogico apagado subiria AVSS por R77"); s4.two("R174", "75k 0.1%", "NWIN", "-2V5A")
s4.two("D17", "BAT54W", "NWIN", "GND", lib="Device:D_Schottky", fp="Diode_SMD:D_SOD-123", Nota="NWIN no baja de -0,3 V si VSYS cae antes que -2,5 V"); s4.two("C107", "100n", "VSYS", "GND"); s4.two("C108", "1n", "PWIN", "GND", Nota="No subir: con 10 nF el pico tras la averia de U6 pasa de 5,5 V"); s4.two("D18", "1N4148W", "WINB", "AN_ON", **DSI); s4.two("D19", "1N4148W", "WINB", "PWR_EN", **DSI, Nota="No usar Schottky: su fuga moveria el corte de pilas")
s4.add("U19", "pinabio:INA180A1DBV", "INA180A1DBV", 445, 165, {5: "+3V3", 3: "VANA", 4: "INV_S", 2: "GND", 1: "IMON"}, MPN="INA180A1IDBVR", Nota="Desde +3V3, no desde VSYS: con el inversor en corto VSYS se hunde. NO usar INA180B: otro patillaje")
s4.add("U20", "pinabio:TPS3700DDC", "TPS3700DDC", 525, 165, {5: "VBAT", 3: "V33_M", 4: "IMON_F", 2: "GND", 1: "AN_ON", 6: "ILIM_N"}, MPN="TPS3700DDCR", Nota="U11 con mas de 40 mA: apaga todo y enclava, sin el firmware. Canal A: sin +3V3 suficiente para U19 no hay parte analogica")
s4.block("Corte de U11 a 40 mA, 15 ms. Independiente del ESP32 y de WINB", 410, 190)
s4.two("R181", "66.5k 1%", "IMON", "IMON_F"); s4.two("R182", "66.5k 1%", "IMON_F", "GND")
s4.two("C109", "470n", "IMON_F", "GND", Nota="No bajar: con 5 ms corta en el arranque"); s4.two("C110", "100n", "+3V3", "GND", Nota="Junto a U19")
s4.two("R179", "64.9k 1%", "+3V3", "V33_M", Nota="AN_ON a 0 si +3V3 baja de unos 2,95 V"); s4.two("R180", "10k", "V33_M", "GND")
s4.two("D23", "1N4148W", "ILIM_N", "AN_ON", **DSI); s4.two("D24", "1N4148W", "ILIM_N", "PWR_EN", **DSI, Nota="Propios, no por WINB: asi un fallo no anula U18 y U20 a la vez. No usar Schottky")
s4.two("C111", "100n", "VBAT", "GND", Nota="Junto a U20")
for i, net in enumerate(("D21_K", "INV_S", "IMON_F", "ILIM_N")):
    s4.add(f"TP{28+i}", "Connector:TestPoint", net, 430 + 25 * i, 275, {1: net}, fp="TestPoint:TestPoint_Pad_D1.5mm")
for i, (net, nota) in enumerate((("AN_ON", "Medida"), ("AN_EN", "Lado de U9 de R96"), ("INV_IN", "Despues de R73. Con R73 quitada debe quedar a 0"), ("IMON_F", "Solo inyeccion; la medida, en TP30"), ("INV_S", "Solo carga; la medida, en TP29"), ("VANA", "Medida de R177, junto a su patilla 1; TP29, junto a la 2 (cuatro hilos)"))):
    s4.add(f"TP{32+i}", "Connector:TestPoint", net, 430 + 25 * i, 300, {1: net}, fp="TestPoint:TestPoint_Pad_D1.5mm", Nota=nota)
s4.texts.append(("Puntos de medida", 216, 185))
for i, net in enumerate(("VSYS", "VANA", "VNEG", "VNEG_F", "VPOS_IN", "N2V5_REG", "P2V5_REG", "-2V5A", "+2V5A", "ADS_DVDD", "GND", "GND", "GND", "GND")):
    s4.add(f"TP{9+i}", "Connector:TestPoint", net, 225 + 25 * (i % 7), 208 + 25 * (i // 7), {1: net}, fp="TestPoint:TestPoint_Pad_D1.5mm")

# ---- Hoja 3: entradas y ADS1299
s2 = Sheet("entradas_ads1299", "Electrodos y ADS1299", "A2")
ads = {60: None, 17: None, 18: "SRB2", 61: "BIASINV", 62: "BIASOUT", 63: "BIASOUT", 64: None, 27: None, 29: None,
       24: "VREFP", 25: "-2V5A", 28: "VCAP1", 30: "VCAP2", 55: "VCAP3", 26: "VCAP4", 31: "GND", 41: "GND",
       34: "ADS_MOSI", 43: "ADS_MISO", 40: "ADS_SCLK", 39: "~{ADS_CS}", 47: "~{ADS_DRDY}", 38: "ADS_START",
       36: "~{ADS_RST}", 35: "~{ADS_PWDN}", 52: "ADS_CLKSEL", 37: "ADS_CLK", 42: "GPIO1", 44: "GPIO2", 45: "GPIO3", 46: "GPIO4"}
ads.update({p: "+2V5A" for p in (19, 21, 22, 54, 56, 59)})
ads.update({p: "-2V5A" for p in (20, 23, 32, 53, 57, 58)})
ads.update({p: "ADS_DVDD" for p in (48, 50)})
ads.update({p: "GND" for p in (33, 49, 51)})
for n in range(1, 9):
    ads[17 - 2 * n], ads[18 - 2 * n] = f"IN{n}N", f"IN{n}P"
s2.add("U8", "Analog_ADC:ADS1299", "ADS1299IPAG", 210, 75, ads, MPN="ADS1299IPAGR")
els = [(f"J{10+n}", f"CH{n}", f"E{n}N", False) for n in range(1, 9)]
els += [("J19", "REF", "E_REF", False), ("J20", "BIAS", "E_BIAS", False)]
els += [(f"J{20+n}", f"CH{n}+ (bipolar)", f"E{n}P", n > 2) for n in range(1, 5)]
for i, (r, v, net, dnp) in enumerate(els):
    s2.add(r, "pinabio:Touchproof_36619", v, 35 + 45 * (i // 7), 30 + 14 * (i % 7), {1: net}, dnp=dnp, MPN="36619 (8R0036619xxF)")
for n in range(5, 9):
    s2.add(f"TP{n}", "Connector:TestPoint", f"CH{n}+", 115 + 25 * ((n - 5) % 2), 40 + 40 * ((n - 5) // 2), {1: f"E{n}P"}, fp="TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm")
# Agrupados por cercanía a los conectores en la placa
prot = ["P_BIAS", "P8N", "P7N", "P6N", "P5N", "P4N", "P4P", "P3N", "P3P", "P2N", "P2P", "P1N", "P1P", "P_REF", None, None]
for k in range(4):
    a = prot[4 * k:4 * k + 4]
    s2.add(f"D{k+1}", "Power_Protection:TPD4E02B04DQA", "TPD4E02B04DQA", 290 + 60 * (k % 2), 35 + 45 * (k // 2),
           {1: a[0], 2: a[1], 4: a[2], 5: a[3], 3: "GND", 8: "GND", 6: None, 7: None, 9: None, 10: None}, MPN="TPD4E02B04DQAR")
s2.add("D22", "Power_Protection:TPD4E02B04DQA", "TPD4E02B04DQA", 410, 35, {1: "P5P", 2: "P6P", 4: "P7P", 5: "P8P", 3: "GND", 8: "GND", 6: None, 7: None, 9: None, 10: None}, dnp=True, MPN="TPD4E02B04DQAR", Nota="Segundo polo de 5 a 8: sin montar")
s2.add("U13", "Amplifier_Operational:OPA376xxDBV", "OPA387DBV", 500, 160, {1: "REF_BUF", 2: "-2V5A", 3: "REF_IN", 4: "REF_BUF", 5: "+2V5A"},
       fp="Package_TO_SOT_SMD:SOT-23-5", MPN="OPA387DBVR", Nota="Alternativa con el mismo patillaje: OPA376AIDBVR")
s2.add("TP23", "Connector:TestPoint", "REF_BUF", 540, 150, {1: "REF_BUF"}, fp="TestPoint:TestPoint_Pad_D1.5mm")
s2.block("Electrodo activo y filtro diferencial", 10, 135)
for n in range(1, 9):
    s2.two(f"R{20+n}", "62k 0.1%", f"P{n}N", f"IN{n}N"); s2.two(f"C{30+n}", "47p C0G 5%", f"IN{n}N", f"IN{n}P")
s2.block("Segundo polo (3 a 8 sin montar) y equilibrado", 110, 135)
for n in range(1, 9):
    s2.two(f"R{30+n}", "62k 0.1%", f"P{n}P", f"IN{n}P", dnp=n > 2); s2.two(f"C{40+n}", "por ajustar", f"IN{n}N", "GND", dnp=True, Nota="Equilibrado de la referencia tras medir")
s2.block("Referencia y BIAS", 210, 135)
s2.two("R39", "62k 0.1%", "P_REF", "REF_IN"); s2.two("C49", "15p C0G 5%", "REF_IN", "GND", Nota="Iguala REF con los canales; ajustar al medir")
s2.two("R90", "220", "REF_BUF", "SRB2", Nota="Estabilidad de U13"); s2.two("C89", "1p C0G", "GPIO1", "REF_IN", dnp=True, Nota="Comprobar el contacto de REF; sin simular")
s2.two("C87", "100n", "+2V5A", "GND"); s2.two("C88", "100n", "GND", "-2V5A")
s2.two("R40", "62k 0.1%", "BIASOUT", "P_BIAS", Nota="Seguridad: limita la corriente de fallo. No reducir"); s2.two("R41", "1M", "BIASOUT", "BIASINV"); s2.two("C50", "100n C0G", "BIASOUT", "BIASINV", "Capacitor_SMD:C_1206_3216Metric")
s2.block("Conector, 62k, 62k, protector, 62k. Seguridad: no reducir ni juntar en la placa", 430, 190)
R12 = "Resistor_SMD:R_1206_3216Metric"
for i in range(1, 9):
    s2.two(f"R{120+i}", "62k 0.1%", f"E{i}N", f"M{i}N", R12); s2.two(f"R{150+i}", "62k 0.1%", f"M{i}N", f"P{i}N")
s2.two("R139", "62k 0.1%", "E_REF", "M_REF", R12); s2.two("R169", "62k 0.1%", "M_REF", "P_REF")
s2.two("R140", "62k 0.1%", "M_BIAS", "E_BIAS", R12); s2.two("R170", "62k 0.1%", "P_BIAS", "M_BIAS")
s2.block("Lo mismo para el segundo polo (3 a 8 sin montar)", 310, 260)
for i in range(1, 9):
    s2.two(f"R{130+i}", "62k 0.1%", f"E{i}P", f"M{i}P", R12, dnp=i > 2); s2.two(f"R{160+i}", "62k 0.1%", f"M{i}P", f"P{i}P", dnp=i > 2)
s2.block("Desacoplos del ADS1299", 310, 135)
s2.two("C51", "100u 6.3V", "VCAP1", "-2V5A", "Capacitor_SMD:C_1206_3216Metric"); s2.two("C103", "100u 6.3V", "VCAP1", "-2V5A", "Capacitor_SMD:C_1206_3216Metric", dnp=True, Nota="Reserva: montar si medir muestra ruido lento por C51"); s2.two("C52", "1u", "VCAP2", "-2V5A")
s2.two("C53", "1u", "VCAP3", "-2V5A"); s2.two("C54", "100n", "VCAP3", "-2V5A"); s2.two("C55", "1u", "VCAP4", "-2V5A")
s2.two("C56", "22u 25V", "VREFP", "-2V5A", C12, Nota="La ficha pide 10 uF reales a 4,5 V: este conserva 16"); s2.two("C57", "100n", "VREFP", "-2V5A")
for i in range(3):
    s2.two(f"C{58+2*i}", "1u", "+2V5A", "-2V5A"); s2.two(f"C{59+2*i}", "100n", "+2V5A", "-2V5A")
s2.two("C101", "1u", "+2V5A", "GND"); s2.two("C102", "1u", "-2V5A", "GND"); s2.two("C64", "1u", "ADS_DVDD", "GND"); s2.two("C65", "100n", "ADS_DVDD", "GND")
s2.block("Niveles fijos y de arranque", 210, 205)
for i, net in enumerate(("GPIO1", "GPIO2", "GPIO3", "GPIO4", "ADS_CLK", "ESP_START", "~{ESP_RST}", "~{ESP_PWDN}")):
    s2.two(f"R{42+i}", "10k", net, "GND")
s2.two("R50", "10k", "ESP_CS", "GND", Nota="El ADS1299 pide entradas bajas al encender"); s2.two("R18", "10k", "ADS_DVDD", "ADS_CLKSEL"); s2.two("R69", "10k", "ESP_SCLK", "GND"); s2.two("R70", "10k", "ESP_MOSI", "GND")

# Búfer alimentado por el propio ADS1299: apagado, sus salidas quedan desconectadas
s2.add("U10", "74xx:74HC244", "SN74LVC244A", 500, 70,
       {1: "GND", 19: "GND", 20: "ADS_DVDD", 10: "GND", 2: "ESP_SCLK", 18: "BUF_SCLK", 4: "ESP_MOSI", 16: "BUF_MOSI", 6: "ESP_CS", 14: "BUF_CS",
        8: "ESP_START", 12: "ADS_START", 17: "~{ESP_RST}", 3: "~{ADS_RST}", 15: "~{ESP_PWDN}", 5: "~{ADS_PWDN}", 13: "GND", 7: None, 11: "GND", 9: None},
       fp="Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm", MPN="SN74LVC244APWR")
s2.block("Búfer de control", 460, 105)
s2.two("C71", "100n", "ADS_DVDD", "GND")

# ---- Hoja 4: microcontrolador
s3 = Sheet("esp32_microsd", "ESP32-S3, microSD y servicio")
esp = {1: "GND", 40: "GND", 41: "GND", 2: "+3V3", 3: "ESP_EN", 27: "ESP_BOOT", 13: "ESP_DN", 14: "ESP_DP",
       37: "TXD0", 36: "RXD0", 39: "VBAT_SNS", 4: "TRIG_IN", 9: "USB_PIN", 10: "AN_EN",
       5: "P25_SNS", 6: "N25_SNS", 7: "DVDD_SNS", 38: "OVP_TEST",
       11: "~{ESP_PWDN}", 12: "~{ESP_RST}", 17: "ESP_START", 18: "ESP_CS", 19: "ESP_MOSI", 20: "ESP_SCLK", 21: "ESP_MISO",
       22: "~{ESP_DRDY}", 23: "LED_ST", 31: "SD_CMD", 32: "SD_CLK_R", 33: "SD_D0", 34: "SD_D1", 35: "SD_D2", 24: "SD_D3",
       25: "SD_DET"}
esp.update({p: None for p in range(1, 42) if p not in esp})
s3.add("U9", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N16R8", 90, 70, esp, MPN="ESP32-S3-WROOM-1-N16R8")
s3.add("J3", "Connector:Micro_SD_Card_Det_Hirose_DM3AT", "microSD", 220, 60,
       {1: "SD_D2", 2: "SD_D3", 3: "SD_CMD", 4: "+3V3", 5: "SD_CLK", 6: "GND", 7: "SD_D0", 8: "SD_D1", 9: "GND", 10: "SD_DET", "SH": "GND"},
       fp="Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5", MPN="DM3AT-SF-PEJM5")
s3.add("SW2", "Switch:SW_Push", "RESET", 320, 35, {1: "ESP_EN", 2: "GND"}, fp="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", MPN="TS-1187A-B-A-B")
s3.add("SW3", "Switch:SW_Push", "BOOT", 320, 50, {1: "ESP_BOOT", 2: "GND"}, fp="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", MPN="TS-1187A-B-A-B")
s3.add("J4", "Connector_Generic:Conn_01x04", "Depuracion (interno)", 320, 70, {1: None, 2: "TXD0", 3: "RXD0", 4: "GND"},
       fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", dnp=True)
s3.add("J5", "Connector_Generic:Conn_01x03", "Marcas ERP (interno, requiere aislador)", 320, 95, {1: None, 2: "TRIG_IN", 3: "GND"},
       fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", dnp=True, Nota="Sin alimentacion a proposito: el aislador lleva la suya")
s3.block("ESP32-S3", 10, 125)
s3.two("R51", "10k", "+3V3", "ESP_EN"); s3.two("C66", "1u", "ESP_EN", "GND"); s3.two("R52", "10k", "+3V3", "ESP_BOOT")
s3.two("C67", "22u", "+3V3", "GND", C10); s3.two("C68", "100n", "+3V3", "GND"); s3.two("R53", "100k", "TRIG_IN", "GND")
s3.two("R54", "1k", "LED_ST", "LED_A"); s3.two("D5", "verde", "GND", "LED_A")
s3.block("SPI: resistencias serie", 125, 125)
s3.two("R55", "33", "BUF_SCLK", "ADS_SCLK"); s3.two("R56", "33", "BUF_MOSI", "ADS_MOSI"); s3.two("R57", "33", "BUF_CS", "~{ADS_CS}")
s3.two("R19", "220", "BUF_MISO", "ESP_MISO"); s3.two("R20", "220", "BUF_DRDY", "~{ESP_DRDY}")
s3.two("R93", "100k", "ADS_MISO", "GND"); s3.two("R94", "100k", "~{ADS_DRDY}", "GND"); s3.two("C92", "100n", "+3V3", "GND")
s3.add("U15", "pinabio:SN74LVC2G125DCU", "SN74LVC2G125DCU", 220, 105, {8: "+3V3", 2: "ADS_MISO", 5: "~{ADS_DRDY}", 1: "GND", 7: "GND", 4: "GND", 6: "BUF_MISO", 3: "BUF_DRDY"}, MPN="SN74LVC2G125DCUR")
s3.block("microSD (SDMMC de 4 bits)", 240, 125)
for i, net in enumerate(("SD_CMD", "SD_D0", "SD_D1", "SD_D2", "SD_D3", "SD_DET")):
    s3.two(f"R{58+i}", "10k", "+3V3", net)
s3.two("R64", "33", "SD_CLK_R", "SD_CLK"); s3.two("C69", "10u", "+3V3", "GND", C10); s3.two("C70", "100n", "+3V3", "GND")

SHEETS = [s1, s5, s4, s2, s3]

# Referencias de compra: piezas.csv manda sobre las escritas arriba
PIEZAS = list(csv.DictReader(open(Path(__file__).with_name("piezas.csv"), encoding="utf8")))
for s in SHEETS:
    for p in s.parts:
        if p["dnp"] or p["ref"][:2] in ("#F", "TP", "NT"):
            continue
        val = {"CH1+ (bipolar)": "CH1+ (bipolar)", "CH2+ (bipolar)": "CH1+ (bipolar)"}.get(p["val"], "CH1" if re.fullmatch(r"CH\d", p["val"]) else p["val"])
        hit = [z for z in PIEZAS if z["valor"] == val and (z["huella"].lower() in (p["fp"] or lib_fp(p["lib"])).lower())]
        assert len(hit) == 1, (p["ref"], p["val"], p["fp"], len(hit))
        p["f"].update(MPN=hit[0]["mpn"], Fabricante=hit[0]["fabricante"], LCSC=hit[0]["lcsc"] or "-", Proveedor=hit[0]["proveedor"])


# ------------------------------------------------------------------ escritura
def fx(size=1.27, *extra):
    return ["effects", ["font", ["size", str(size), str(size)]], *extra]


def n(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


use = defaultdict(set)
count = defaultdict(int)
for s in SHEETS:
    for p in s.parts:
        for net in set(p["nets"].values()) - {None}:
            use[net].add(s.file)
        for net in p["nets"].values():
            count[net] += 1
bad = [k for k, v in count.items() if k and v < 2]
refs = [p["ref"] for s in SHEETS for p in s.parts]
assert not bad, f"redes con un solo pin: {bad}"
assert len(refs) == len(set(refs)), [r for r in refs if refs.count(r) > 1]
ROOT = uid("root")


def write_sheet(s, page):
    libs, body, seen = {}, [], set()
    path = Q(f"/{ROOT}/{uid('sheet', s.file)}")
    for p in s.parts:
        if p["lib"] not in libs:
            libs[p["lib"]] = lib_symbol(p["lib"])
        sym = libs[p["lib"]]
        pins = pins_of(sym)
        miss, extra = set(pins) - set(p["nets"]), set(p["nets"]) - set(pins)
        assert not miss and not extra, (p["ref"], "faltan", miss, "sobran", extra)
        props = {x[1]: x[2] for x in sym if x[0] == "property"}
        two = p["rot"] == 90 or p["lib"] in ("Device:LED", "Device:D_Schottky")
        ys = [v[1] for v in pins.values()]
        ry, vy = (p["y"] - 3.3, p["y"] + 3.3) if two else (p["y"] - max(ys) - 8.89, p["y"] - max(ys) - 6.35)
        if p["lib"].endswith("36619"):
            ry, vy = p["y"] - 3.81, p["y"] + 3.81
        if p["lib"] in ("Analog_ADC:ADS1299", "RF_Module:ESP32-S3-WROOM-1", "Connector:USB_C_Receptacle_USB2.0_16P"):
            ry, vy = p["y"] - 1.27, p["y"] + 1.27
        fxo = -12.7 if p["ref"] in ("U1", "U10", "U13", "Q2", "Q3", "Q4", "Q6", "Q7", "Q8", "Q9") else 0
        if p["lib"] in ("Device:D", "Device:D_TVS"):
            ry, vy = p["y"] - 3.3, p["y"] + 3.3
        flag = p["ref"].startswith("#")
        inst = ["symbol", ["lib_id", Q(p["lib"])], ["at", n(p["x"]), n(p["y"]), str(p["rot"])], ["unit", "1"],
                ["exclude_from_sim", "no"], ["in_bom", "no" if flag or p["ref"][:2] in ("TP", "NT") else "yes"],
                ["on_board", "yes"], ["dnp", "yes" if p["dnp"] else "no"], ["uuid", uid(p["ref"])]]
        tr = str(p["rot"])
        fields = [("Reference", p["ref"], ry, flag), ("Value", p["val"], vy, flag),
                  ("Footprint", p["fp"] or props.get("Footprint", ""), p["y"], True),
                  ("Datasheet", props.get("Datasheet", "") or "", p["y"], True)]
        fields += [(k, v, p["y"], True) for k, v in p["f"].items()]
        for k, v, y, hide in fields:
            inst.append(["property", Q(k), Q(v), ["at", n(p["x"] + fxo), n(y), tr], fx(1.27, *([["hide", "yes"]] if hide else []))])
        for num in pins:
            inst.append(["pin", Q(num), ["uuid", uid(p["ref"], num)]])
        inst.append(["instances", ["project", Q(PROJ), ["path", path, ["reference", Q(p["ref"])], ["unit", "1"]]]])
        body.append(inst)
        at = {}
        for num, (px, py, ang, _) in pins.items():
            if p["rot"] == 90:
                px, py, ang = -py, px, (ang + 90) % 360
            x, y = p["x"] + px, p["y"] - py
            net = p["nets"][num]
            key = (n(x), n(y))
            if key in at:
                assert at[key] == net, (p["ref"], num, "pines superpuestos con redes distintas")
                continue
            at[key] = net
            assert key not in seen, (p["ref"], num, "choca con otro componente")
            seen.add(key)
            if net is None:
                body.append(["no_connect", ["at", *key], ["uuid", uid("nc", p["ref"], num)]])
                continue
            la = {0: 180, 180: 0, 270: 90, 90: 270}[ang]
            dx, dy = {0: (2.54, 0), 180: (-2.54, 0), 90: (0, -2.54), 270: (0, 2.54)}[la]
            end = [n(x + dx), n(y + dy)]
            body.append(["wire", ["pts", ["xy", *key], ["xy", *end]], ["stroke", ["width", "0"], ["type", "default"]],
                         ["uuid", uid("w", p["ref"], num)]])
            just = ["justify", "right" if la in (180, 270) else "left"]
            if True:  # etiquetas globales en todas las redes: se leen mejor y no se solapan
                body.append(["global_label", Q(net), ["shape", "passive"], ["at", *end, str(la)], fx(1.27, just),
                             ["uuid", uid("l", p["ref"], num)]])
            else:
                body.append(["label", Q(net), ["at", *end, str(la)], fx(1.27, just + ["bottom"]), ["uuid", uid("l", p["ref"], num)]])
    for i, (t, x, y) in enumerate(s.texts):
        body.append(["text", Q(t), ["exclude_from_sim", "no"], ["at", n(x), n(y), "0"], fx(2.2, ["justify", "left"]), ["uuid", uid("t", s.file, i)]])
    for k, sym in libs.items():
        sym[1] = Q(k)
    doc = ["kicad_sch", ["version", VER], ["generator", Q("eeschema")], ["generator_version", Q("9.0")], ["uuid", uid("file", s.file)],
           ["paper", Q(s.papel)], ["title_block", ["title", Q(f"PinaEEG - {s.title}")], ["date", Q("2026-12-31")], ["rev", Q("0.88")],
                                ["comment", "1", Q("Borrador sin validar. Probar en banco antes de conectar a personas.")]],
           ["lib_symbols", *libs.values()], *body]
    (OUT / f"{s.file}.kicad_sch").write_text(dump(doc) + "\n", encoding="utf8", newline="\n")


for i, s in enumerate(SHEETS):
    write_sheet(s, i + 2)
root = ["kicad_sch", ["version", VER], ["generator", Q("eeschema")], ["generator_version", Q("9.0")], ["uuid", ROOT], ["paper", Q("A3")],
        ["title_block", ["title", Q("PinaEEG")], ["date", Q("2026-12-31")], ["rev", Q("0.88")],
         ["comment", "1", Q("Borrador sin validar. Probar en banco antes de conectar a personas.")]], ["lib_symbols"]]
for i, s in enumerate(SHEETS):
    x, y = 25.4 + 81.28 * (i % 2), 40.64 + 60.96 * (i // 2)
    root.append(["sheet", ["at", n(x), n(y)], ["size", "71.12", "38.1"], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"],
                 ["stroke", ["width", "0.1524"], ["type", "solid"]], ["fill", ["color", "0", "0", "0", "0.0000"]], ["uuid", uid("sheet", s.file)],
                 ["property", Q("Sheetname"), Q(s.title), ["at", n(x), n(y - 0.75), "0"], fx(1.6, ["justify", "left", "bottom"])],
                 ["property", Q("Sheetfile"), Q(f"{s.file}.kicad_sch"), ["at", n(x), n(y + 38.8), "0"], fx(1.27, ["justify", "left", "top"])],
                 ["instances", ["project", Q(PROJ), ["path", Q(f"/{ROOT}"), ["page", Q(str(i + 2))]]]]])
root.append(["sheet_instances", ["path", Q("/"), ["page", Q("1")]]])
(OUT / f"{PROJ}.kicad_sch").write_text(dump(root) + "\n", encoding="utf8", newline="\n")
lib = ["kicad_symbol_lib", ["version", "20241209"], ["generator", Q("kicad_symbol_editor")], ["generator_version", Q("9.0")], *OWN.values()]
(OUT / "pinabio.kicad_sym").write_text(dump(lib) + "\n", encoding="utf8", newline="\n")
(OUT / "sym-lib-table").write_text('(sym_lib_table\n  (version 7)\n  (lib (name "pinabio")(type "KiCad")(uri "${KIPRJMOD}/pinabio.kicad_sym")(options "")(descr "Símbolos de PinaEEG"))\n)\n', encoding="utf8", newline="\n")
(OUT / "fp-lib-table").write_text('(fp_lib_table\n  (version 7)\n  (lib (name "pinabio")(type "KiCad")(uri "${KIPRJMOD}/pinabio.pretty")(options "")(descr "Huellas de PinaEEG"))\n)\n', encoding="utf8", newline="\n")
pro = OUT / f"{PROJ}.kicad_pro"
if not pro.exists():
    pro.write_text('{\n  "meta": {"filename": "PinaEEG.kicad_pro", "version": 1}\n}\n', encoding="utf8", newline="\n")
print("componentes:", len([r for r in refs if not r.startswith("#")]), "redes:", len([k for k in count if k]))
