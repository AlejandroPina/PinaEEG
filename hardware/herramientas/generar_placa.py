"""Genera la placa de PinaEEG: contorno, colocación, planos y reglas. Sin trazar.

Ejecutar con el Python de KiCad: python generar_placa.py <carpeta footprints> <netlist>
"""
import sys
from pathlib import Path

import json

import numpy as np
import pcbnew
from pcbnew import B_Cu, F_Cu, In1_Cu, In2_Cu, VECTOR2I, FromMM

from sexp import parse

FPDIR, NETLIST = Path(sys.argv[1]), Path(sys.argv[2])
OUT = Path(__file__).resolve().parent.parent
W, H = 146.0, 90.0
XB = 30.0            # eje de la barrera
BX1, BX2 = 25.95, 34.05   # 8,1 mm
BY1, BY2 = 46.0, 54.1
P = lambda x, y: VECTOR2I(FromMM(x), FromMM(y))

doc = {x[0]: x for x in parse(NETLIST.read_text(encoding="utf8")) if isinstance(x, list)}
get = lambda n, k: next((y[1:] for y in n if isinstance(y, list) and y[0] == k), None)
pcb_file = OUT / "PinaEEG.kicad_pcb"
b = pcbnew.CreateEmptyBoard()
b.SetCopperLayerCount(4)
for capa in (In1_Cu, In2_Cu):
    b.SetLayerType(capa, pcbnew.LT_POWER)      # el trazador no pone señales en los planos
ds = b.GetDesignSettings()
ds.SetBoardThickness(FromMM(1.6))
ds.m_TrackMinWidth = FromMM(0.127)
ds.m_MinClearance = FromMM(0.127)
ds.m_ViasMinSize = FromMM(0.5)
ds.m_MinThroughDrill = FromMM(0.2)
ds.m_ViasMinAnnularWidth = FromMM(0.1)
ds.m_CopperEdgeClearance = FromMM(0.3)
ds.m_HoleClearance = FromMM(0.19)
ds.m_HoleToHoleMin = FromMM(0.25)

# --- redes y huellas
nets, pinnet = {}, {}
for n in doc["nets"][1:]:
    name = get(n, "name")[0]
    ni = pcbnew.NETINFO_ITEM(b, name)
    b.Add(ni)
    nets[name] = ni
    for y in n:
        if isinstance(y, list) and y[0] == "node":
            pinnet[(get(y, "ref")[0], get(y, "pin")[0])] = ni
fps = {}
for c in doc["components"][1:]:
    ref = get(c, "ref")[0]
    lib, name = get(c, "footprint")[0].split(":")
    path = OUT / "pinabio.pretty" if lib == "pinabio" else FPDIR / f"{lib}.pretty"
    f = pcbnew.FootprintLoad(str(path), name)
    assert f, (ref, lib, name)
    f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetReference(ref)
    f.SetValue(get(c, "value")[0])
    sheet = get(c, "sheetpath")
    ts = next(x[1] for x in sheet if x[0] == "tstamps")
    f.SetPath(pcbnew.KIID_PATH(ts + get(c, "tstamps")[0]))
    props = [get(x + [], "name")[0] for x in c if isinstance(x, list) and x[0] == "property"]
    if "dnp" in props:
        f.SetDNP(True)
    if "exclude_from_bom" in props:
        f.SetExcludedFromBOM(True)
    f.SetField("Datasheet", (get(c, "datasheet") or [""])[0])
    f.GetField("Datasheet").SetVisible(False)
    for k in ("MPN", "Nota", "Fabricante", "Proveedor", "LCSC"):
        v = next((get(x, "value")[0] for x in c if isinstance(x, list) and x[0] == "property" and get(x, "name")[0] == k), None)
        if v:
            f.SetField(k, v)
            f.GetField(k).SetVisible(False)
    for p in f.Pads():
        ni = pinnet.get((ref, p.GetNumber()))
        if ni:
            p.SetNet(ni)
    f.Value().SetVisible(False)
    t = f.Reference()
    t.SetTextSize(P(0.8, 0.8))
    t.SetTextThickness(FromMM(0.12))
    if ref[0] in "RCJD" and ref != "D5" or ref[:2] == "FB":
        t.SetLayer(pcbnew.F_Fab)      # la monta la fábrica: serigrafía solo con lo útil
        t.SetTextSize(P(0.5, 0.5))
        t.SetTextThickness(FromMM(0.08))
    b.Add(f)
    fps[ref] = f

placed = {}      # ref -> rectángulo ocupado


def cbox(f, m=0.0):
    cy = f.GetCourtyard(F_Cu if False else pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    k = 1e6
    return bb.GetLeft() / k - m, bb.GetTop() / k - m, bb.GetRight() / k + m, bb.GetBottom() / k + m


def put(ref, x, y, rot=0, box=None):
    f = fps[ref]
    f.SetOrientationDegrees(rot)
    f.SetPosition(P(x, y))
    placed[ref] = box or cbox(f)


# --- colocación fija
put("J1", 13.5, 3.675, 180)
put("U1", 13.5, 13.0, 90)
put("U2", XB, 16.0, 0)
put("PS1", XB - 12.7, 42.8, 90)
put("J2", 42.0, 6.0, 180)
put("SW1", 55.5, 2.4, 180)
put("U3", 53.0, 21.0, 0)
put("U4", 69.0, 12.0, 0)
put("L1", 73.5, 12.0, 270)
put("U5", 69.0, 27.0, 0)
put("L2", 69.0, 22.3, 0)
put("U7", 78.0, 38.0, 90)
put("U10", 90.0, 38.0, 0)
put("Q1", 43.5, 19.5, 0)
put("U6", 58.5, 50.0, 270)
put("NT1", 62.0, 46.3, 90, box=(60.5, 42.8, 63.5, 49.8))
put("J3", 92.0, 8.75, 180)
put("U9", 130.5, 12.8, 0, box=(120.5, 0, 140.5, 26.4))
placed["antena"] = (106, 0, W, 7.5)
put("SW2", 118.0, 33.5, 0)
put("SW3", 128.0, 33.5, 0)
put("J4", 114.0, 40.5, 90)
put("J5", 128.0, 40.5, 90)
put("D5", 103.0, 1.6, 0)
XA, YA = 74.0, 51.0
put("U8", XA, YA, 90)
orden = ["J20", "J18", "J17", "J16", "J15", "J14", "J24", "J13", "J23", "J12", "J22", "J11", "J21", "J19"]
XC = {}
for i, r in enumerate(orden):
    XC[r] = 14.5 + 9.0 * i
    put(r, XC[r], H - 12.4, 270)
for d, k in (("D1", 1.5), ("D2", 4.5), ("D3", 9.5), ("D4", 12.5)):
    put(d, 14.5 + 9 * k, 72.8, 90)
# entradas: los 16 pines del ADC salen en orden IN8N, IN8P ... IN1N, IN1P
for k in range(8):
    n, x = 8 - k, XA + (k - 3.5) * 4.0
    put(f"R{20+n}", x - 1.0, 68.6, 90)
    put(f"R{30+n}", x + 1.0, 68.6, 90)
    put(f"C{30+n}", x, 65.4, 0)
    put(f"C{40+n}", x, 63.2, 0)
    if n > 4:
        put(f"TP{n}", x + 1.0, 72.2)
put("R39", XA + 18.0, 68.6, 90)
put("C49", XA + 18.0, 65.4, 0)
for x, y in ((4.5, 41.0), (4.5, H - 4.5), (W - 4.5, 46.5), (W - 4.5, H - 4.5)):
    m = pcbnew.FootprintLoad(str(FPDIR / "MountingHole.pretty"), "MountingHole_3.2mm_M3")
    ref = f"H{len([k for k in placed if k[0] == 'H']) + 1}"
    m.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3"))
    m.SetReference(ref)
    m.SetBoardOnly(True)
    m.SetExcludedFromBOM(True)
    m.SetExcludedFromPosFiles(True)
    m.Value().SetVisible(False)
    m.Reference().SetVisible(False)
    m.SetPosition(P(x, y))
    b.Add(m)
    fps[ref] = m
    placed[ref] = (x - 3.7, y - 3.7, x + 3.7, y + 3.7)


# --- colocación automática del resto: junto a los pines indicados
def zona(ref):
    ns = {p.GetNetname().split("/")[-1] for p in fps[ref].Pads()}
    if ns & {"GND_USB", "VBUS_IN", "VBUS_USB", "CC1", "CC2", "USB_DP", "USB_DN"}:
        return (0.7, 0.7, BX1 - 0.3, BY1 - 0.3)
    if ns & {"GNDA"}:
        return (36.0, 46.6, W - 1, 74)
    if ns & {"BIASOUT", "BIASINV"}:
        return (50.0, 46.2, W - 1, 74)
    return (BX2 + 0.5, 0.7, W - 0.7, 46.0)


def pad(ref, num):
    q = fps[ref].FindPadByNumber(str(num)).GetPosition()
    return q.x / 1e6, q.y / 1e6


def auto(ref, t1, t2=None, w2=0.35, gap=0.12):
    """Busca el hueco libre que deja el pad 1 junto a t1 (y el pad 2 junto a t2)."""
    f, (zx1, zy1, zx2, zy2) = fps[ref], zona(ref)
    a = pad(*t1) if t1 else None
    c = pad(*t2) if t2 else None
    o = a or c
    best = None
    others = np.array(list(placed.values()))
    R = np.arange(-80, 81) * 0.25
    gx = (round(o[0] * 4) / 4 + R)[:, None]
    gy = (round(o[1] * 4) / 4 + R)[None, :]
    for rot in (0, 90, 180, 270):
        f.SetOrientationDegrees(rot)
        f.SetPosition(P(0, 0))
        x1, y1, x2, y2 = cbox(f, gap)
        p1, p2 = pad(ref, 1), pad(ref, 2)
        s = np.zeros((len(R), len(R)))
        if a:
            s = s + abs(gx + p1[0] - a[0]) + abs(gy + p1[1] - a[1])
        if c:
            s = s + (w2 if a else 1) * (abs(gx + p2[0] - c[0]) + abs(gy + p2[1] - c[1]))
        ok = (gx + x1 >= zx1) & (gy + y1 >= zy1) & (gx + x2 <= zx2) & (gy + y2 <= zy2)
        for q in others:
            ok &= ~((gx + x1 < q[2]) & (gx + x2 > q[0]) & (gy + y1 < q[3]) & (gy + y2 > q[1]))
        s = np.where(ok, s, np.inf)
        k = np.unravel_index(np.argmin(s), s.shape)
        if np.isfinite(s[k]) and (best is None or s[k] < best[0]):
            best = (float(s[k]), float(gx[k[0], 0]), float(gy[0, k[1]]), rot)
    assert best, f"sin hueco para {ref}"
    put(ref, *best[1:])
    return best[0]


AUTO = [
    # ADS1299: primero lo crítico
    ("C54", ("U8", 55), ("U8", 53)), ("C53", ("U8", 55), ("U8", 53)), ("C57", ("U8", 24), ("U8", 25)),
    ("C56", ("U8", 24), ("U8", 25)), ("C59", ("U8", 54), ("U8", 53)), ("C61", ("U8", 21), ("U8", 20)),
    ("C63", ("U8", 56), ("U8", 57)), ("C65", ("U8", 48), ("U8", 49)), ("C52", ("U8", 30), ("U8", 32)),
    ("C55", ("U8", 26), ("U8", 25)), ("C51", ("U8", 28), ("U8", 32)), ("C60", ("U8", 21), ("U8", 20)),
    ("C58", ("U8", 59), ("U8", 58)), ("C62", ("U8", 54), ("U8", 53)), ("C64", ("U8", 48), ("U8", 49)),
    ("R41", ("U8", 63), ("U8", 61)), ("C50", ("U8", 63), ("U8", 61)), ("R40", ("U8", 63), None),
    ("C20", ("U6", 1), ("U6", 2)), ("C19", ("U6", 4), ("U6", 2)),
    # convertidores
    ("C14", ("U4", 10), ("U4", 8)), ("C15", ("U4", 6), ("U4", 8)), ("C16", ("U4", 6), ("U4", 8)),
    ("R13", ("U4", 4), ("U4", 3)), ("R12", ("U4", 6), ("U4", 4), 1.5),
    ("C17", ("U5", 3), ("U5", 4)), ("C18", ("U5", 6), ("U5", 4)), ("R16", ("U5", 1), ("U5", 4)), ("R15", ("U5", 6), ("U5", 1), 1.5),
    ("C21", ("U7", 1), ("U7", 2)), ("C22", ("U7", 5), ("U7", 2)), ("FB1", ("U5", 6), ("U6", 4)), ("R17", ("U5", 2), ("U5", 4)),
    # cargador
    ("C12", ("U3", 2), None), ("C11", ("U3", 10), None), ("R3", ("U3", 12), None), ("R4", ("U3", 16), None), ("R5", ("U3", 15), None),
    ("R6", ("U3", 14), None), ("R7", ("U3", 1), None), ("R8", ("U3", 7), None), ("R9", ("U3", 9), None), ("R14", ("SW1", 2), None),
    # aislamiento
    ("R65", None, ("U2", 6)), ("R66", None, ("U2", 7)), ("R67", ("U2", 11), None), ("R68", ("U2", 10), None),
    ("C8", ("U2", 16), ("U2", 15)), ("C10", ("U2", 14), ("U2", 15)), ("C9", ("U2", 14), ("U2", 15)), ("C7", ("PS1", 14), ("PS1", 16)),
    ("C6", ("PS1", 14), ("PS1", 16)), ("C3", ("U2", 1), ("U2", 2)), ("C5", ("U2", 3), ("U2", 2)), ("C4", ("U2", 3), ("U2", 2)),
    ("C2", ("PS1", 23), ("PS1", 2)), ("C1", ("PS1", 23), ("PS1", 2)), ("F1", ("J1", "A4"), ("U1", 5)), ("R1", ("J1", "A5"), None), ("R2", ("J1", "B5"), None),
    ("C71", ("U10", 20), ("U10", 10)), ("R71", ("Q1", 3), None),
    # ESP32 y microSD
    ("C68", ("U9", 2), ("U9", 1)), ("C67", ("U9", 2), ("U9", 1)), ("C66", ("U9", 3), None), ("R51", None, ("U9", 3)), ("R52", None, ("U9", 27)),
    ("C13", ("U9", 39), None), ("R11", ("U9", 39), None), ("R10", None, ("U9", 39)), ("R53", ("U9", 4), None),
    ("R55", ("U10", 18), None), ("R56", ("U10", 16), None), ("R57", ("U10", 14), None), ("R69", ("U10", 2), None), ("R70", ("U10", 4), None),
    ("C70", ("J3", 4), ("J3", 6)), ("C69", ("J3", 4), ("J3", 6)), ("R64", ("U9", 32), None), ("R58", None, ("J3", 3)), ("R59", None, ("J3", 7)),
    ("R60", None, ("J3", 8)), ("R61", None, ("J3", 1)), ("R62", None, ("J3", 2)), ("R63", None, ("J3", 10)), ("R54", None, ("D5", 2)),
]
for t in AUTO:
    auto(*t)
for i, net in enumerate(("42", "44", "45", "46", "37")):
    auto(f"R{42+i}", ("U8", net))
for r, p in (("R47", 8), ("R48", 17), ("R49", 15), ("R50", 6)):
    auto(r, ("U10", p))
missing = set(fps) - set(placed)
assert not missing, missing


# --- contorno, barrera y zonas
def seg(x1, y1, x2, y2, layer, w=0.1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(FromMM(w))
    b.Add(s)


for a in ((0, 0, W, 0), (W, 0, W, H), (W, H, 0, H), (0, H, 0, 0)):
    seg(*a, pcbnew.Edge_Cuts)


def zone(pts, layers, net=None, name="", prio=0, keep=False, fill_ok=False):
    z = pcbnew.ZONE(b)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(l)
    z.SetLayerSet(ls)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in pts:
        ol.Append(FromMM(x), FromMM(y))
    z.SetZoneName(name)
    if keep:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(name != "SIN_PISTAS_DIGITALES"); z.SetDoNotAllowZoneFills(not fill_ok)
        z.SetDoNotAllowPads(not fill_ok); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(nets[net])
        z.SetAssignedPriority(prio)
        z.SetLocalClearance(FromMM(0.25))
        z.SetMinThickness(FromMM(0.2))
        z.SetThermalReliefGap(FromMM(0.25))
        z.SetThermalReliefSpokeWidth(FromMM(0.3))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)


ALL = (F_Cu, In1_Cu, In2_Cu, B_Cu)
zone([(BX1, 0), (BX2, 0), (BX2, BY2), (0, BY2), (0, BY1), (BX1, BY1)], ALL, name="BARRERA_8mm", keep=True)
zone([(106.5, 0), (W, 0), (W, 6.4), (106.5, 6.4)], ALL, name="ANTENA", keep=True)
zone([(92, 46.4), (145.4, 46.4), (145.4, 64), (92, 64)], (F_Cu, B_Cu), name="SIN_PISTAS_DIGITALES", keep=True, fill_ok=True)
# El SPI no debe correr sobre la separación de masas
zone([(80.2, 45.2), (92, 45.2), (92, 46.7), (80.2, 46.7)], (F_Cu, B_Cu), name="RANURA", keep=True, fill_ok=True)
zone([(78.6, 45.9), (79.3, 45.9), (79.3, 49.7), (78.6, 49.7)], (B_Cu,), name="SIN_PISTAS_DIGITALES", keep=True, fill_ok=True)
# El trazador no conoce el cobre del puente entre masas: sin esto lo cortocircuita
zone([(60.7, 43.9), (63.3, 43.9), (63.3, 48.7), (60.7, 48.7)], (F_Cu, B_Cu), name="PUENTE_MASAS", keep=True, fill_ok=True)
YS = 46.3      # división entre masa digital y analógica
e = 0.5
ext = [(e, e), (BX1, e), (BX1, BY1), (e, BY1)]
dig = [(BX2, e), (W - e, e), (W - e, YS - .15), (78.7, YS - .15), (78.7, 49.35), (69.7, 49.35), (69.7, 48.98), (66.7, 48.98), (66.7, 47.95), (65.1, 47.95), (65.1, YS - .15), (BX2, YS - .15)]      # bajo U8, masa digital en su lado digital
ana = [(BX2, YS + .15), (64.8, YS + .15), (64.8, 48.25), (66.4, 48.25), (66.4, 49.28), (69.4, 49.28), (69.4, 49.65), (79, 49.65), (79, YS + .15), (W - e, YS + .15), (W - e, H - e), (e, H - e), (e, BY2), (BX2, BY2)]
zone(ext, ALL, "GND_USB", "EXTERNO")
zone(dig, (F_Cu, In1_Cu, B_Cu), "GND", "DIGITAL")
zone(dig, (In2_Cu,), "+3V3", "3V3")
zone(ana, (F_Cu, In1_Cu, B_Cu), "GNDA", "ANALOGICO")
zone(ana, (In2_Cu,), "+5VA", "5VA")


def label(t, x, y, s=1.2, just=0, layer=pcbnew.F_SilkS):
    q = pcbnew.PCB_TEXT(b)
    q.SetText(t); q.SetPosition(P(x, y)); q.SetLayer(layer)
    q.SetTextSize(P(s, s)); q.SetTextThickness(FromMM(s * 0.15))
    b.Add(q)


for r, x in XC.items():
    label(fps[r].GetValue().replace(" (bipolar)", ""), x, 74.9, 1.0)
for r in "D5 SW1 TP5 TP6 TP7 TP8 U10 U2 U3 U4 U7 U8".split():      # rótulos que pisan pads u otros textos; siguen en la capa de montaje
    fps[r].Reference().SetVisible(False)
label("PinaEEG v0.2  BORRADOR", 122, 60, 1.6)
label("NO CONECTAR A PERSONAS", 122, 63, 1.4)
label("USB", 5, 9.5, 1.2)
label("ON/OFF", 62.5, 2.0, 0.9)
label("microSD", 80.0, 1.6, 0.9)
label("RESET", 118, 37.2, 0.9)
label("BOOT", 128, 37.2, 0.9)
for n, t in ((1, "+"), (2, "T"), (3, "-")):      # polaridad tomada del propio pad, no escrita a mano
    label(t, pad("J2", n)[0], 12.1, 1.2)
label("BAT", 42, 13.8, 0.9)
label("AISLAMIENTO 8 mm", 13, 50.0, 1.4)
seg(XB, 0.8, XB, 9.5, pcbnew.F_SilkS, .2)

# --- reglas y clases de red (van en el .kicad_pro)
EXT = ["GND_USB", "VBUS_IN", "VBUS_USB", "CC1", "CC2", "USB_DP", "USB_DN", "ISO_3V3_1", "ISO_UDP", "ISO_UDN"]
POT = ["VSYS", "V_ISO", "+3V3", "VBAT", "V5P3", "V5P3_F", "+5VA", "BB_L1", "BB_L2", "BST_SW", "ADS_DVDD"]
full = lambda n: next(k for k in nets if k.split("/")[-1] == n)
nc_ext = {p.GetNetname() for r, nums in (("J1", None),) for p in fps[r].Pads()
          if p.GetNetname().startswith("unconnected") and (nums is None or p.GetNumber() in nums)}
cls = lambda n, clr, w, prio: {"name": n, "clearance": clr, "track_width": w, "via_diameter": 0.6, "via_drill": 0.3, "microvia_diameter": 0.3,
                               "microvia_drill": 0.1, "diff_pair_gap": 0.15, "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25, "wire_width": 6,
                               "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": prio}
pat = [{"netclass": "Externo", "pattern": full(n)} for n in EXT] + [{"netclass": "Externo", "pattern": n} for n in sorted(nc_ext)]
pat += [{"netclass": "Potencia", "pattern": full(n)} for n in POT]
pat += [{"netclass": "Electrodo", "pattern": n} for n in nets if n.split("/")[-1].startswith(("E_", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "IN", "SRB2", "BIAS"))]
pro_file = OUT / "PinaEEG.kicad_pro"
pro = json.loads(pro_file.read_text(encoding="utf8"))
pro["net_settings"] = {"classes": [cls("Default", 0.15, 0.2, 2147483647), cls("Externo", 0.15, 0.25, 0), cls("Potencia", 0.15, 0.3, 1), cls("Electrodo", 0.2, 0.15, 2)],
                       "meta": {"version": 5}, "net_colors": None, "netclass_assignments": None, "netclass_patterns": pat}
bd = pro.setdefault("board", {}).setdefault("design_settings", {})
bd["rules"] = {"min_clearance": 0.11, "min_track_width": 0.127, "min_via_diameter": 0.5, "min_through_hole_diameter": 0.2, "min_via_annular_width": 0.1,
               "min_copper_edge_clearance": 0.3, "min_hole_clearance": 0.19, "min_hole_to_hole": 0.25, "min_connection": 0.0, "min_resolved_spokes": 1,
               "min_silk_clearance": 0.0, "min_text_height": 0.5, "min_text_thickness": 0.08, "solder_mask_to_copper_clearance": 0.0, "use_height_for_length_calcs": True}

b.BuildConnectivity()
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(str(pcb_file), b, True)
pro_file.write_text(json.dumps(pro, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
tot = sum(1 for f in fps.values())
print("huellas en placa:", tot, "tamaño", W, "x", H, "conexiones sin trazar:", b.GetConnectivity().GetUnconnectedCount(False))
