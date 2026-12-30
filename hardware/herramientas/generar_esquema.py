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
    ("TRV2-0511M", 20.32, [("1", "+VIN", PI), ("2", "-VIN", PI)], [("9", "+VOUT", PO), ("7", "-VOUT", P)],
     "DC/DC aislado 5 V a 5 V, 2 W, 2xMOPP, 5 kVAC", "https://www.tracopower.com/sites/default/files/products/datasheets/trv2m_datasheet.pdf",
     "pinabio:Converter_DCDC_TRACO_TRV2M_Single"),
    ("VOL618A", 12.7, [("1", "A", P), ("2", "K", P)], [("4", "C", P), ("3", "E", P)],
     "Optoacoplador, 5 kVrms, 8 mm, CTR minimo 100 % a 1 mA (-3)", "https://www.vishay.com/docs/82405/vol618a.pdf", "pinabio:Vishay_LSOP-4_VOL618A"),
    ("TPS63802DLA", 20.32, [("10", "VIN", PI), ("1", "EN", I), ("2", "MODE", I), ("3", "AGND", PI), ("8", "GND", PI)],
     [("6", "VOUT", PO), ("4", "FB", I), ("5", "PG", OC), ("9", "L1", P), ("7", "L2", P)],
     "Reductor-elevador 2 A", "https://www.ti.com/lit/ds/symlink/tps63802.pdf",
     "pinabio:Texas_DLA0010A_VSON-HR-10_2x3mm_P0.5mm"),
    ("TPS22918DBV", 17.78, [("1", "VIN", PI), ("3", "ON", I), ("2", "GND", PI)], [("6", "VOUT", PO), ("5", "QOD", P), ("4", "CT", P)],
     "Interruptor de carga con rampa y descarga", "https://www.ti.com/lit/ds/symlink/tps22918.pdf", "Package_TO_SOT_SMD:SOT-23-6"),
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

# ---- Hoja 1: carga, batería y bloqueo. El USB de carga (GND_CHG) y el de datos (GND_USB) no comparten nada
s1 = Sheet("alimentacion", "Carga aislada, bloqueo, batería y 3,3 V")
s1.texts += [("USB DE CARGA (GND_CHG)", 15, 18), ("LADO PACIENTE (GND)", 200, 18)]


def usb_c(gnd, vbus, cc1, cc2, dp, dn):
    d = {k: gnd for k in ("A1", "A12", "B1", "B12", "SH")}
    d.update({k: vbus for k in ("A4", "A9", "B4", "B9")})
    d.update({"A5": cc1, "B5": cc2, "A6": dp, "B6": dp, "A7": dn, "B7": dn, "A8": None, "B8": None})
    return d


FUSB = "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"
s1.add("J7", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", 35, 55, usb_c("GND_CHG", "VBUS_CHG", "CHG_CC1", "CHG_CC2", None, None),
       fp=FUSB, MPN="USB4105-GF-A", Nota="CARGA: sin datos. Con tension aqui el equipo no funciona")
s1.add("PS1", "pinabio:TRV2-0511M", "TRV 2-0511M", 165, 60, {1: "VCHG", 2: "GND_CHG", 9: "V_ISO", 7: "GND"}, MPN="TRV 2-0511M")
s1.add("U3", "Battery_Management:BQ24074RGT", "BQ24074RGT", 245, 55,
       {13: "V_ISO", 8: "GND", 17: "GND", 4: "GND", 5: "V_ISO", 6: "GND", 12: "BQ_ILIM", 14: "BQ_TMR", 15: "BQ_ITERM",
        16: "BQ_ISET", 1: "BQ_TS", 2: "VBAT", 3: "VBAT", 10: "VSYS", 11: "VSYS", 7: "~{PGOOD}", 9: "~{CHG}"},
       MPN="BQ24074RGTR")
s1.add("J2", "Connector_Generic:Conn_01x03", "LiPo con NTC", 300, 45, {1: "BAT_IN", 2: "BQ_TS", 3: "GND"},
       fp="Connector_JST:JST_PH_S3B-PH-SM4-TB_1x03-1MP_P2.00mm_Horizontal", MPN="S3B-PH-SM4-TB")
s1.add("Q6", "Transistor_FET:AO3401A", "AO3401A", 330, 105, {1: "BAT_G", 2: "VBAT", 3: "BAT_IN"}, fp="Package_TO_SOT_SMD:SOT-23", MPN="AO3401A",
       Nota="Bateria al reves: no conduce si VBAT ya ha bajado (esperar 10 s al cambiarla)")
s1.add("D11", "Diode:BAT54C", "BAT54C", 270, 105, {1: "GND", 2: "GND", 3: "BQ_TS"}, fp="Package_TO_SOT_SMD:SOT-23", MPN="BAT54C,215",
       Nota="Protege TS con la bateria al reves")
s1.add("SW1", "Switch:SW_SPDT", "ENCENDIDO", 300, 75, {1: "VSYS", 2: "SW_ON", 3: "GND"},
       fp="Button_Switch_SMD:SW_SPDT_PCM12", MPN="PCM12SMTR")
s1.add("U4", "pinabio:TPS63802DLA", "TPS63802DLA", 370, 45,
       {10: "VSYS", 1: "PWR_EN", 2: "PWR_EN", 3: "GND", 8: "GND", 6: "+3V3", 4: "FB_3V3", 5: None, 9: "BB_L1", 7: "BB_L2"},
       MPN="TPS63802DLAR")
s1.add("NT1", "Device:NetTie_2", "AGND-DGND", 385, 105, {1: "GNDA", 2: "GND"}, fp="NetTie:NetTie-2_SMD_Pad2.0mm")

s1.block("USB de carga", 10, 105)
s1.two("F2", "1A PTC", "VBUS_CHG", "VCHG"); s1.two("C92", "100u 25V", "VCHG", "GND_CHG", "Capacitor_SMD:CP_Elec_6.3x7.7", dnp=True, Nota="Solo si al enchufar aparecen picos en VCHG")
s1.two("R98", "5.1k", "CHG_CC1", "GND_CHG"); s1.two("R99", "5.1k", "CHG_CC2", "GND_CHG")
s1.two("C90", "4.7u 25V", "VCHG", "GND_CHG", C10); s1.two("C91", "100n", "VCHG", "GND_CHG")
s1.flag(10, "VCHG"); s1.flag(11, "GND_CHG")
s1.block("Salida aislada: solo hay tensión al cargar", 10, 165)
s1.two("C6", "10u 25V", "V_ISO", "GND", C10); s1.two("C7", "1u", "V_ISO", "GND"); s1.two("C8", "100n", "V_ISO", "GND")
s1.two("R97", "2.2k 1%", "V_ISO", "LED_CHG"); s1.two("D10", "verde", "~{CHG}", "LED_CHG"); s1.flag(3, "GND")
s1.block("REGLA: cargando no funciona. U14 (directo del USB de carga) y Q4 apagan todo; Q5, la parte analógica", 10, 215)
s1.add("U14", "pinabio:VOL618A", "VOL618A-3", 165, 90, {1: "OPTO_A", 2: "GND_CHG", 4: "PWR_EN", 3: "GND"}, MPN="VOL618A-3T")
s1.add("Q4", "Transistor_BJT:Q_NPN_BEC", "MMBT3904", 130, 245, {1: "BLK_B1", 2: "GND", 3: "PWR_EN"}, fp="Package_TO_SOT_SMD:SOT-23", MPN="MMBT3904")
s1.add("Q5", "Transistor_BJT:Q_NPN_BEC", "MMBT3904", 175, 245, {1: "BLK_B2", 2: "GND", 3: "AN_ON"}, fp="Package_TO_SOT_SMD:SOT-23", MPN="MMBT3904")
s1.two("R91", "100k", "SW_ON", "PWR_EN"); s1.two("R96", "1k", "AN_EN", "AN_ON")
s1.two("R92", "10k", "V_ISO", "BLK_B1"); s1.two("R93", "10k", "BLK_B1", "GND")
s1.two("R94", "10k", "V_ISO", "BLK_B2"); s1.two("R95", "10k", "BLK_B2", "GND")
s1.two("R100", "2.2k 1%", "VBUS_CHG", "OPTO_A", Nota="Antes de F2: detecta el cargador aunque fallen F2 o PS1")
s1.block("Cargador: entrada 324 mA, carga máx. 405 mA, 9 h", 110, 125)
s1.two("R3", "4.7k 1%", "BQ_ILIM", "GND"); s1.two("R4", "2.2k 1%", "BQ_ISET", "GND")
s1.two("R5", "3k 1%", "BQ_ITERM", "GND"); s1.two("R6", "68k 1%", "BQ_TMR", "GND")
s1.two("R7", "10k", "BQ_TS", "GND", dnp=True, Nota="Solo si la bateria no lleva NTC")
s1.two("C11", "10u", "VSYS", "GND", C10); s1.two("C12", "10u", "VBAT", "GND", C10)
s1.two("R101", "10k", "BAT_G", "GND"); s1.two("R102", "47k", "VBAT", "GND", Nota="Descarga VBAT al quitar la bateria")
s1.two("R8", "100k", "~{PGOOD}", "+3V3")
s1.two("R10", "1M 1%", "VANA", "VBAT_SNS", Nota="Desde VANA: sin tension con el ESP32 apagado"); s1.two("R11", "1M 1%", "VBAT_SNS", "GND"); s1.two("C13", "100n", "VBAT_SNS", "GND")
s1.block("3,3 V digital", 210, 125)
s1.two("L1", "470n 7.5A", "BB_L1", "BB_L2", "Inductor_SMD:L_Changjiang_FXL0420")
s1.two("R12", "511k 1%", "+3V3", "FB_3V3"); s1.two("R13", "91k 1%", "FB_3V3", "GND")
s1.two("C14", "10u", "VSYS", "GND", C10); s1.two("C15", "22u", "+3V3", "GND", C10); s1.two("C16", "22u", "+3V3", "GND", C10)
s1.two("R14", "1M", "PWR_EN", "GND")

# ---- USB de datos: el PC alimenta solo su lado del aislador; el otro lado va a los 3,3 V de la batería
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
s4 = Sheet("alimentacion_analogica", "Alimentación del ADS1299: -2,5 V, +2,5 V y 3,0 V")
s4.add("U5", "pinabio:TPS22918DBV", "TPS22918DBV", 60, 35, {1: "VSYS", 3: "AN_ON", 2: "GND", 6: "VANA", 5: "SW_QOD", 4: "SW_CT"}, MPN="TPS22918DBVR")
s4.add("U11", "pinabio:LM2664M6", "LM2664M6", 165, 35, {5: "INV_IN", 4: "INV_SD", 1: "GND", 2: "VNEG", 6: "INV_CP", 3: "INV_CM"}, MPN="LM2664M6X/NOPB")
s4.add("U12", "Regulator_Linear:TPS72325DBV", "TPS72325DBV", 265, 38, {1: "GNDA", 2: "VNEG_F", 3: "VANA", 4: "NR_N", 5: "N2V5_REG"}, MPN="TPS72325DBVR")
s4.add("U6", "pinabio:TPS73225DBV", "TPS73225DBV", 365, 35, {1: "VPOS_IN", 3: "POS_EN", 2: "GNDA", 5: "P2V5_REG", 4: "NR_P"}, MPN="TPS73225DBVR")
s4.add("U7", "Regulator_Linear:TPS7A20xxxDBV", "TPS7A2030PDBVR", 60, 160,
       {1: "VANA", 2: "GND", 3: "DIG_EN", 4: None, 5: "ADS_DVDD"}, fp="Package_TO_SOT_SMD:SOT-23-5", MPN="TPS7A2030PDBVR")
s4.add("Q2", "Transistor_BJT:Q_NPN_BEC", "MMBT3904", 165, 160, {1: "PERM_B", 2: "-2V5A", 3: "PERM_C"}, fp="Package_TO_SOT_SMD:SOT-23", MPN="MMBT3904")
s4.add("Q3", "Transistor_BJT:Q_PNP_BEC", "MMBT3906", 205, 160, {1: "PERM_PB", 2: "VANA", 3: "PERM_P"}, fp="Package_TO_SOT_SMD:SOT-23", MPN="MMBT3906")
s4.add("J6", "Connector_Generic:Conn_01x03", "Fuente externa +-2,5 V", 290, 160, {1: "+2V5A", 2: "GNDA", 3: "-2V5A"},
       fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", dnp=True, Nota="Solo pruebas: retirar antes R73, R76 y R79")
SCH = dict(lib="Device:D_Schottky", fp="Diode_SMD:D_SOD-123")
s4.block("Interruptor de entrada", 10, 60)
s4.two("C17", "10u", "VSYS", "GND", C10); s4.two("C72", "1n", "SW_CT", "GND")
s4.two("R72", "2.2k 1%", "VANA", "SW_QOD", Nota="Descarga lenta: protege a U7 al apagar"); s4.two("C73", "1u", "VANA", "GND")
s4.block("Inversor", 110, 60)
s4.two("R73", "4.7", "VANA", "INV_IN", Nota="Retirar para parar el inversor en pruebas"); s4.two("C74", "10u", "INV_IN", "GND", C10)
s4.two("R74", "1k", "INV_IN", "INV_SD"); s4.two("C75", "10u", "INV_CP", "INV_CM", C10)
s4.two("C76", "10u", "GND", "VNEG", C10); s4.two("R75", "4.7", "VNEG", "VNEG_F"); s4.two("C77", "2.2u 25V", "GNDA", "VNEG_F", C10, Nota="Maximo 2,2 uF en la version antigua de U12")
s4.flag(5, "INV_IN"); s4.flag(6, "VNEG_F")
s4.block("-2,5 V (AVSS): el doble de condensador que +2,5 V", 210, 60)
s4.two("C78", "10n", "NR_N", "GNDA"); s4.two("C79", "22u", "GNDA", "N2V5_REG", C10)
s4.two("R76", "0", "N2V5_REG", "-2V5A", Nota="Retirar para usar J6"); s4.two("C80", "22u", "GNDA", "-2V5A", C10)
s4.two("R77", "2.2k 1%", "GNDA", "-2V5A"); s4.two("D7", "B5819W", "N2V5_REG", "VNEG_F", **SCH)
s4.two("D6", "B5819W", "GNDA", "-2V5A", **SCH); s4.flag(7, "-2V5A"); s4.flag(4, "GNDA")
s4.block("+2,5 V (AVDD)", 310, 60)
s4.two("R78", "10", "VANA", "VPOS_IN"); s4.two("C81", "10u", "VPOS_IN", "GNDA", C10)
s4.two("C82", "10n", "NR_P", "GNDA"); s4.two("C83", "10u", "P2V5_REG", "GNDA", C10)
s4.two("R79", "0", "P2V5_REG", "+2V5A", Nota="Retirar para usar J6"); s4.two("C84", "10u", "+2V5A", "GNDA", C10)
s4.two("R80", "2.2k 1%", "+2V5A", "GNDA"); s4.two("D8", "B5819W", "+2V5A", "GNDA", **SCH)
s4.flag(8, "VPOS_IN"); s4.flag(9, "+2V5A")
s4.block("3,0 V digital del ADS1299 y U10", 10, 185)
s4.two("C86", "1u", "VANA", "GND"); s4.two("C22", "4.7u 25V", "ADS_DVDD", "GND", C10)
s4.two("R87", "10k", "+2V5A", "DIG_EN"); s4.two("R88", "10k", "DIG_EN", "GND")
s4.two("R89", "2.2k 1%", "ADS_DVDD", "GND"); s4.two("D9", "B5819W", "VANA", "ADS_DVDD", **SCH)
s4.two("R17", "100k", "AN_EN", "GND")
s4.block("Permiso: +2,5 V solo si ya hay -2,5 V", 110, 185)
s4.two("R81", "100k", "GNDA", "PERM_B"); s4.two("R82", "56k", "PERM_B", "-2V5A")
s4.two("R83", "47k", "PERM_C", "PERM_PB"); s4.two("R84", "100k", "VANA", "PERM_PB")
s4.two("R85", "10k", "PERM_P", "POS_EN"); s4.two("R86", "27k", "POS_EN", "GNDA"); s4.two("C85", "1n", "POS_EN", "GNDA")
s4.texts.append(("Puntos de medida", 216, 185))
for i, net in enumerate(("VSYS", "VANA", "VNEG", "VNEG_F", "VPOS_IN", "N2V5_REG", "P2V5_REG", "-2V5A", "+2V5A", "ADS_DVDD", "GNDA", "GNDA", "GND", "GND")):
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
           {1: a[0], 2: a[1], 4: a[2], 5: a[3], 3: "GNDA", 8: "GNDA", 6: None, 7: None, 9: None, 10: None}, MPN="TPD4E02B04DQAR")
s2.add("U13", "Amplifier_Operational:OPA376xxDBV", "OPA387DBV", 500, 160, {1: "REF_BUF", 2: "-2V5A", 3: "REF_IN", 4: "REF_BUF", 5: "+2V5A"},
       fp="Package_TO_SOT_SMD:SOT-23-5", MPN="OPA387DBVR", Nota="Alternativa con el mismo patillaje: OPA376AIDBVR")
s2.add("TP23", "Connector:TestPoint", "REF_BUF", 540, 150, {1: "REF_BUF"}, fp="TestPoint:TestPoint_Pad_D1.5mm")
s2.block("Electrodo activo y filtro diferencial", 10, 135)
for n in range(1, 9):
    s2.two(f"R{20+n}", "75k 0.1%", f"P{n}N", f"IN{n}N"); s2.two(f"C{30+n}", "47p C0G 5%", f"IN{n}N", f"IN{n}P")
s2.block("Segundo polo (3 a 8 sin montar) y equilibrado", 110, 135)
for n in range(1, 9):
    s2.two(f"R{30+n}", *(("75k 0.1%", f"P{n}P") if n < 5 else ("150k 0.1%", f"E{n}P")), f"IN{n}P", dnp=n > 2); s2.two(f"C{40+n}", "por ajustar", f"IN{n}N", "GNDA", dnp=True, Nota="Equilibrado de la referencia tras medir")
s2.block("Referencia y BIAS", 210, 135)
s2.two("R39", "75k 0.1%", "P_REF", "REF_IN"); s2.two("C49", "15p C0G 5%", "REF_IN", "GNDA", Nota="Iguala REF con los canales; ajustar al medir")
s2.two("R90", "220", "REF_BUF", "SRB2", Nota="Estabilidad de U13"); s2.two("C89", "1p C0G", "GPIO1", "REF_IN", dnp=True, Nota="Comprobar el contacto de REF; sin simular")
s2.two("C87", "100n", "+2V5A", "GNDA"); s2.two("C88", "100n", "GNDA", "-2V5A")
s2.two("R40", "75k 0.1%", "BIASOUT", "P_BIAS", Nota="Seguridad: limita la corriente de fallo. No reducir"); s2.two("R41", "1M", "BIASOUT", "BIASINV"); s2.two("C50", "100n C0G", "BIASOUT", "BIASINV", "Capacitor_SMD:C_1206_3216Metric")
s2.block("Primera mitad: conector, 75k, protector. Seguridad, no reducir", 310, 238)
R12 = "Resistor_SMD:R_1206_3216Metric"
for i in range(1, 9):
    s2.two(f"R{120+i}", "75k 0.1%", f"E{i}N", f"P{i}N", R12)
for i in range(1, 5):
    s2.two(f"R{130+i}", "75k 0.1%", f"E{i}P", f"P{i}P", R12, dnp=i > 2)
s2.two("R139", "75k 0.1%", "E_REF", "P_REF", R12); s2.two("R140", "75k 0.1%", "P_BIAS", "E_BIAS", R12)
s2.block("Desacoplos del ADS1299", 310, 135)
s2.two("C51", "100u 6.3V", "VCAP1", "-2V5A", "Capacitor_SMD:C_1210_3225Metric"); s2.two("C52", "1u", "VCAP2", "-2V5A")
s2.two("C53", "1u", "VCAP3", "-2V5A"); s2.two("C54", "100n", "VCAP3", "-2V5A"); s2.two("C55", "1u", "VCAP4", "-2V5A")
s2.two("C56", "10u", "VREFP", "-2V5A", C10); s2.two("C57", "100n", "VREFP", "-2V5A")
for i in range(3):
    s2.two(f"C{58+2*i}", "1u", "+2V5A", "-2V5A"); s2.two(f"C{59+2*i}", "100n", "+2V5A", "-2V5A")
s2.two("C64", "1u", "ADS_DVDD", "GND"); s2.two("C65", "100n", "ADS_DVDD", "GND")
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
       37: "TXD0", 36: "RXD0", 39: "VBAT_SNS", 4: "TRIG_IN", 8: "~{PGOOD}", 9: "USB_PIN", 10: "AN_EN",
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
s3.add("J5", "Connector_Generic:Conn_01x03", "Marcas ERP (interno, requiere aislador)", 320, 95, {1: "+3V3", 2: "TRIG_IN", 3: "GND"},
       fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", dnp=True, Nota="+3V3 es salida: no alimentar desde aqui")
s3.block("ESP32-S3", 10, 125)
s3.two("R51", "10k", "+3V3", "ESP_EN"); s3.two("C66", "1u", "ESP_EN", "GND"); s3.two("R52", "10k", "+3V3", "ESP_BOOT")
s3.two("C67", "22u", "+3V3", "GND", C10); s3.two("C68", "100n", "+3V3", "GND"); s3.two("R53", "100k", "TRIG_IN", "GND")
s3.two("R54", "1k", "LED_ST", "LED_A"); s3.two("D5", "verde", "GND", "LED_A")
s3.block("SPI: resistencias serie", 125, 125)
s3.two("R55", "33", "BUF_SCLK", "ADS_SCLK"); s3.two("R56", "33", "BUF_MOSI", "ADS_MOSI"); s3.two("R57", "33", "BUF_CS", "~{ADS_CS}")
s3.two("R19", "220", "ADS_MISO", "ESP_MISO"); s3.two("R20", "220", "~{ADS_DRDY}", "~{ESP_DRDY}")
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
        if p["lib"] in ("Analog_ADC:ADS1299", "RF_Module:ESP32-S3-WROOM-1", "Battery_Management:BQ24074RGT", "Connector:USB_C_Receptacle_USB2.0_16P"):
            ry, vy = p["y"] - 1.27, p["y"] + 1.27
        fxo = -12.7 if p["ref"] in ("U1", "U10", "U13", "Q2", "Q3", "Q4", "Q5", "Q6") else 0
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
           ["paper", Q(s.papel)], ["title_block", ["title", Q(f"PinaEEG - {s.title}")], ["date", Q("2026-12-30")], ["rev", Q("0.6")],
                                ["comment", "1", Q("Borrador sin validar. Probar en banco antes de conectar a personas.")]],
           ["lib_symbols", *libs.values()], *body]
    (OUT / f"{s.file}.kicad_sch").write_text(dump(doc) + "\n", encoding="utf8", newline="\n")


for i, s in enumerate(SHEETS):
    write_sheet(s, i + 2)
root = ["kicad_sch", ["version", VER], ["generator", Q("eeschema")], ["generator_version", Q("9.0")], ["uuid", ROOT], ["paper", Q("A3")],
        ["title_block", ["title", Q("PinaEEG")], ["date", Q("2026-12-30")], ["rev", Q("0.6")],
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
