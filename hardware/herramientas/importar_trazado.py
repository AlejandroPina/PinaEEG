"""Importa el trazado de Freerouting (.ses), rellena planos, cose masas y mide redes críticas.

Uso (Python de KiCad): python importar_trazado.py <placa.kicad_pcb> <archivo.ses>
"""
import math
import sys
from collections import defaultdict

import pcbnew

path, ses = sys.argv[1:3]
b = pcbnew.LoadBoard(path)
assert pcbnew.ImportSpecctraSES(b, ses), "no se pudo importar el trazado"

# --- vías de masa: una junto a cada pad de masa y una malla general, solo donde caben
MM = 1000000
ZONAS = {"GND_USB": [(1.2, 1.2, 25.3, 45.3)], "GND": [(34.7, 1.2, 105.8, 45.5), (105.8, 7.2, 144.8, 45.5)],
         "GNDA": [(34.7, 47.2, 144.8, 88.8), (1.2, 54.8, 34.7, 88.8)]}
RV, CL = 0.3, 0.2            # radio de vía y margen, mm
short = lambda n: n.split("/")[-1]
obst, hol = [], []           # (caja, objeto, red, capas)


def add(it):
    bb = it.GetBoundingBox()
    obst.append(((bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM), it))


for f in b.GetFootprints():
    for p in f.Pads():
        add(p)
for t in b.GetTracks():
    add(t)
KEEP = [z for f in b.GetFootprints() for z in f.Zones() if z.GetDoNotAllowVias() or z.GetDoNotAllowTracks()] + \
       [z for z in b.Zones() if z.GetIsRuleArea() and z.GetZoneName() != "SIN_PISTAS_DIGITALES"]
CAPAS = (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu)


def libre(shape, bb, net, capas, via):
    for (x1, y1, x2, y2), it in obst:
        if x1 > bb[2] + 0.5 or x2 < bb[0] - 0.5 or y1 > bb[3] + 0.5 or y2 < bb[1] - 0.5:
            continue
        esvia = it.GetClass() == "PCB_VIA"
        if via and (esvia or (it.GetClass() == "PAD" and it.GetDrillSizeX())):     # taladro con taladro
            if it.GetEffectiveShape(pcbnew.F_Cu).Collide(shape, int(0.1 * MM)):
                return False
        if via and it.GetClass() == "PAD" and it.IsOnLayer(pcbnew.F_Cu) and it.GetEffectiveShape(pcbnew.F_Cu).Collide(shape, int(0.05 * MM)):
            return False                                    # nunca vía dentro de un pad
        if short(it.GetNetname()) == net:
            continue
        for l in capas:
            if it.IsOnLayer(l) and it.GetEffectiveShape(l).Collide(shape, int(CL * MM)):
                return False
        if it.GetClass() == "PAD" and it.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and it.GetEffectiveShape(pcbnew.F_Cu).Collide(shape, int(0.3 * MM)):
            return False
    return not any(z.Outline().Collide(shape.Centre() if via else shape, int((RV + 0.05) * MM)) for z in KEEP)


def via(x, y, net, code, desde=None):
    if not any(a <= x <= c and d <= y <= e for a, d, c, e in ZONAS[net]):
        return False
    pos = pcbnew.VECTOR2I(int(x * MM), int(y * MM))
    if not libre(pcbnew.SHAPE_CIRCLE(pos, int(RV * MM)), (x - RV, y - RV, x + RV, y + RV), net, CAPAS, True):
        return False
    if desde is not None:
        sg = pcbnew.SHAPE_SEGMENT(desde, pos, int(0.25 * MM))
        xs, ys = sorted((desde.x / MM, x)), sorted((desde.y / MM, y))
        if not libre(sg, (xs[0] - .2, ys[0] - .2, xs[1] + .2, ys[1] + .2), net, (pcbnew.F_Cu,), False):
            return False
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(desde); t.SetEnd(pos); t.SetWidth(int(0.25 * MM)); t.SetLayer(pcbnew.F_Cu); t.SetNetCode(code)
        b.Add(t); add(t)
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pos); v.SetWidth(int(2 * RV * MM)); v.SetDrill(int(0.3 * MM)); v.SetNetCode(code)
    b.Add(v); add(v)
    return True


npad = nmalla = 0
sin = []
for f in b.GetFootprints():
    for p in f.Pads():
        net = short(p.GetNetname())
        if net not in ZONAS or p.GetDrillSizeX() or f.GetReference() in ("U9", "NT1"):
            continue
        c = p.GetPosition()
        cand = [(r, a) for r in (0.8, 0.95, 1.1, 1.3, 1.6, 2.0) for a in range(0, 360, 15)]
        if any(via(c.x / MM + r * math.cos(math.radians(a)), c.y / MM + r * math.sin(math.radians(a)), net, p.GetNetCode(), c) for r, a in cand):
            npad += 1
        else:
            sin.append(f"{f.GetReference()}.{p.GetNumber()}")
codes = {short(str(k)): n.GetNetCode() for k, n in b.GetNetsByName().items()}
for net, rs in ZONAS.items():
    for x1, y1, x2, y2 in rs:
        for i in range(int((x2 - x1) / 5) + 1):
            for j in range(int((y2 - y1) / 5) + 1):
                nmalla += any(via(x1 + 5 * i + dx, y1 + 5 * j + dy, net, codes[net]) for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2)))
print("vías junto a pads:", npad, "malla:", nmalla, "pads de masa sin vía propia:", sin)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.BuildConnectivity()

largo, vias = defaultdict(float), defaultdict(int)
capas = defaultdict(float)
for t in b.GetTracks():
    n = t.GetNetname().split("/")[-1]
    if t.GetClass() == "PCB_VIA":
        vias[n] += 1
    else:
        largo[n] += t.GetLength() / 1e6
        capas[b.GetLayerName(t.GetLayer())] += t.GetLength() / 1e6
print("sin trazar:", b.GetConnectivity().GetUnconnectedCount(False), "| mm por capa:", {k: round(v) for k, v in capas.items()}, "| vias:", sum(vias.values()))
for n in ("USB_DP", "USB_DN", "ESP_DP", "ESP_DN", "ADS_SCLK", "ADS_MISO", "BB_L1", "BB_L2", "BST_SW", "FB_3V3", "FB_5V3", "VCAP1", "VREFP", "SRB2",
          "BIASOUT", "BIASINV", "VSYS", "VBAT", "V_ISO", "V5P3_F", *[f"IN{i}{s}" for i in range(1, 9) for s in "NP"], *[f"E{i}N" for i in range(1, 9)], "E1P", "E2P", "E_REF", "E_BIAS"):
    print(f"{n}:{largo[n]:.0f}mm/{vias[n]}v", end="  ")
print()
pcbnew.SaveBoard(path, b, True)
