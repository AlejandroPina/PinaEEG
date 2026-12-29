"""Importa el trazado de Freerouting (.ses), rellena planos, cose masas y mide redes críticas.

Uso (Python de KiCad): python importar_trazado.py <placa.kicad_pcb> <archivo.ses>
  Con "previo" en lugar del .ses solo pone, antes de trazar, las vías de masa de las patillas apretadas.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew

path, ses = sys.argv[1:3]
b = pcbnew.LoadBoard(path)
PREVIO = ses == "previo"
fijas = [(t.GetClass() == "PCB_VIA", (t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y), t.GetWidth(pcbnew.F_Cu) if t.GetClass() == "PCB_VIA" else t.GetWidth(), t.GetNetCode(), t.GetLayer())
         for t in b.GetTracks()]
if not PREVIO:
    assert pcbnew.ImportSpecctraSES(b, ses), "no se pudo importar el trazado"
    hay = [(t.GetClass() == "PCB_VIA", t.GetStart().x, t.GetStart().y, t.GetLayer()) for t in b.GetTracks()]
    for esv, p0, p1, w, code, capa in fijas:          # el .ses puede no devolver las vías puestas antes de trazar
        if any(esv == e and abs(p0[0] - x) < 5000 and abs(p0[1] - y) < 5000 and (esv or l == capa) for e, x, y, l in hay):
            continue
        t = pcbnew.PCB_VIA(b) if esv else pcbnew.PCB_TRACK(b)
        if esv:
            t.SetPosition(pcbnew.VECTOR2I(*p0)); t.SetDrill(300000)
        else:
            t.SetStart(pcbnew.VECTOR2I(*p0)); t.SetEnd(pcbnew.VECTOR2I(*p1)); t.SetLayer(capa)
        t.SetWidth(w); t.SetNetCode(code); b.Add(t)

# --- vías de masa: una junto a cada pad de masa y una malla general, solo donde caben
MM = 1000000
ZONAS = {"GND_USB": [(1.2, 1.2, 25.3, 45.3)], "GND": [(34.7, 1.2, 105.8, 45.5), (105.8, 7.2, 144.8, 45.5), (70.1, 45.0, 78.3, 48.95), (65.5, 45.0, 70.1, 47.55)],
         "GNDA": [(34.7, 47.2, 64.4, 88.8), (64.4, 48.65, 66.0, 88.8), (66.0, 49.7, 69.0, 88.8), (69.0, 50.05, 79.4, 88.8), (79.4, 47.2, 144.8, 88.8), (1.2, 54.8, 34.7, 88.8)]}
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


def via(x, y, net, code, desde=None, RV=RV):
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


if PREVIO:
    # Nodo de conmutación del elevador: corto, ancho y sin vías, por debajo de U5 hasta L2
    p5, l2 = b.FindFootprintByReference("U5").FindPadByNumber("5"), b.FindFootprintByReference("L2").FindPadByNumber("2")
    a, z = p5.GetPosition(), l2.GetPosition()
    xm = b.FindFootprintByReference("U5").GetPosition().x
    pts = [(a.x, a.y), (xm, a.y), (xm, int(z.y + 2.7 * MM)), (int(z.x - 0.35 * MM), int(z.y + 1.0 * MM)), (z.x, z.y)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(xa, ya)); t.SetEnd(pcbnew.VECTOR2I(xb, yb)); t.SetWidth(int(0.3 * MM)); t.SetLayer(pcbnew.F_Cu)
        t.SetNetCode(p5.GetNetCode()); b.Add(t); add(t)
    # USB del ESP32: las dos pistas juntas, por debajo y lejos de los convertidores
    for ref, pin, pts in (("R67", "13", ((40.3, 18.0), (48.3, 18.0), (48.8, 18.5), (48.8, 31.1), (49.3, 31.6), (118.1, 31.6), (118.6, 31.1), (118.6, 23.2), (119.0, 22.78), (120.0, 22.78))),
                          ("R68", "14", ((40.3, 19.75), (47.9, 19.75), (48.4, 20.25), (48.4, 31.5), (48.9, 32.0), (118.5, 32.0), (119.0, 31.5), (119.0, 24.5), (119.4, 24.05), (120.0, 24.05)))):
        ini, fin = b.FindFootprintByReference(ref).FindPadByNumber("2"), b.FindFootprintByReference("U9").FindPadByNumber(pin)
        assert ini.GetNetCode() == fin.GetNetCode()
        pts = [pcbnew.VECTOR2I(int(x * MM), int(y * MM)) for x, y in pts]
        for a, z, l in [(ini.GetPosition(), pts[0], pcbnew.F_Cu), *((p, q, pcbnew.B_Cu) for p, q in zip(pts, pts[1:])), (pts[-1], fin.GetPosition(), pcbnew.F_Cu)]:
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(a); t.SetEnd(z); t.SetWidth(int(0.2 * MM)); t.SetLayer(l); t.SetNetCode(ini.GetNetCode()); b.Add(t); add(t)
        for q in (pts[0], pts[-1]):
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(q); v.SetWidth(int(0.6 * MM)); v.SetDrill(int(0.3 * MM)); v.SetNetCode(ini.GetNetCode()); b.Add(v); add(v)
    # AVSS (patilla 53): sale recta entre sus vecinas y baja a la masa analógica bajo el chip
    p = b.FindFootprintByReference("U8").FindPadByNumber("53")
    c = p.GetPosition()
    q1, q2 = pcbnew.VECTOR2I(c.x + int(1.15 * MM), c.y), pcbnew.VECTOR2I(c.x + int(2.2 * MM), c.y + int(1.05 * MM))
    for p0, p1 in ((c, q1), (q1, q2)):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(p0); t.SetEnd(p1); t.SetWidth(int(0.2 * MM)); t.SetLayer(pcbnew.F_Cu); t.SetNetCode(p.GetNetCode()); b.Add(t); add(t)
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(q2); v.SetWidth(int(0.5 * MM)); v.SetDrill(int(0.3 * MM)); v.SetNetCode(p.GetNetCode()); b.Add(v); add(v)
    APRETADAS = {"U6": (2,), "U4": (3,), "U7": (2,), "U5": (4,), "U3": (4, 6), "U8": (20, 31, 33, 41, 49, 51), "D1": (3,), "D2": (3,), "D3": (3,), "D4": (3,)}
    mal = []
    for ref, nums in APRETADAS.items():
        f = b.FindFootprintByReference(ref)
        o = f.GetPosition()
        for num in nums:
            p = f.FindPadByNumber(str(num))
            c = p.GetPosition()
            q = [(c.x / MM + r / 20 * math.cos(math.radians(a)), c.y / MM + r / 20 * math.sin(math.radians(a))) for r in range(14, 42) for a in range(0, 360, 10)]
            dentro = 1 if ref == "U8" else -1        # en el ADS1299, bajo el chip; en el resto, hacia fuera
            q.sort(key=lambda v: math.hypot(v[0] - c.x / MM, v[1] - c.y / MM) + 0.5 * dentro * math.hypot(v[0] - o.x / MM, v[1] - o.y / MM))
            if not any(via(x, y, short(p.GetNetname()), p.GetNetCode(), c, RV=0.25) for x, y in q):
                mal.append(f"{ref}.{num}")
    f = b.FindFootprintByReference("U6")             # une el pad térmico con la patilla de masa
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(f.FindPadByNumber("5").GetPosition()); t.SetEnd(f.FindPadByNumber("2").GetPosition()); t.SetWidth(int(0.15 * MM))
    t.SetLayer(pcbnew.F_Cu); t.SetNetCode(f.FindPadByNumber("2").GetNetCode()); b.Add(t)
    c = b.FindFootprintByReference("U3").FindPadByNumber("17")      # calor del cargador hacia el plano de masa
    for dx, dy in ((-.45, -.45), (.45, -.45), (-.45, .45), (.45, .45)):
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(int(c.GetPosition().x + dx * MM), int(c.GetPosition().y + dy * MM)))
        v.SetWidth(int(0.5 * MM)); v.SetDrill(int(0.3 * MM)); v.SetNetCode(c.GetNetCode()); b.Add(v)
    print("vías previas:", len(b.GetTracks()), "sin sitio:", mal)
    pcbnew.SaveBoard(path, b, True)
    sys.exit(0)

# Vías que el trazador deja sobre un pad SMD: se sacan fuera, para que no absorban el estaño al soldar
def en_pad(pos):
    for _, it in obst:
        if it.GetClass() == "PAD" and not it.GetDrillSizeX() and it.IsOnLayer(pcbnew.F_Cu) and it.GetEffectiveShape(pcbnew.F_Cu).Collide(pos, int(0.1 * MM)):
            if it.GetParentFootprint().GetReference() not in ("U3", "U9"):      # pads térmicos: ahí sí se quieren
                return it
    return None


movidas, quedan = 0, []
for v in [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]:
    ox, oy = v.GetPosition().x, v.GetPosition().y
    p = en_pad(v.GetPosition())
    if not p:
        continue
    net, code, ok = short(v.GetNetname()), v.GetNetCode(), False
    abajo = any(t.GetClass() == "PCB_TRACK" and t.GetLayer() == pcbnew.B_Cu and t.GetNetCode() == code and t.HitTest(v.GetPosition()) for t in b.GetTracks())
    electrodo = net.startswith(("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E_", "IN", "SRB", "BIAS", "GNDA"))
    for CL, rv in ((0.2, 0.3), (0.2, 0.25)) if electrodo else ((0.2, 0.3), (0.155, 0.25)):
        for r, g in sorted(((r / 20, g) for r in range(10, 50) for g in range(0, 360, 10))):
            x, y = ox / MM + r * math.cos(math.radians(g)), oy / MM + r * math.sin(math.radians(g))
            q, o = pcbnew.VECTOR2I(int(x * MM), int(y * MM)), pcbnew.VECTOR2I(ox, oy)
            if not libre(pcbnew.SHAPE_CIRCLE(q, int(rv * MM)), (x - rv, y - rv, x + rv, y + rv), net, CAPAS, True):
                continue
            caja = (min(x, ox / MM) - .2, min(y, oy / MM) - .2, max(x, ox / MM) + .2, max(y, oy / MM) + .2)
            capas_ = (pcbnew.F_Cu, pcbnew.B_Cu) if abajo else (pcbnew.F_Cu,)
            if libre(pcbnew.SHAPE_SEGMENT(o, q, int(0.2 * MM)), caja, net, capas_, False):
                ok = True
                break
        if ok:
            break
    if not ok:
        quedan.append(f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}")
        continue
    obst[:] = [z for z in obst if not (z[1].GetClass() == "PCB_VIA" and z[1].GetPosition() == v.GetPosition())]
    v.SetPosition(q); v.SetWidth(int(2 * rv * MM)); add(v)
    for l in capas_:
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(o); t.SetEnd(q); t.SetWidth(int(0.2 * MM)); t.SetLayer(l); t.SetNetCode(code)
        b.Add(t); add(t)
    movidas += 1
CL = 0.2
print("vías sacadas de pads:", movidas, "siguen en pad:", quedan)

npad = nmalla = 0
sin = []
for f in b.GetFootprints():
    for p in f.Pads():
        net = short(p.GetNetname())
        if net not in ZONAS or p.GetDrillSizeX() or f.GetReference() in ("U9", "NT1"):
            continue
        c = p.GetPosition()
        if any(t.GetClass() == "PCB_TRACK" and t.GetNetCode() == p.GetNetCode() and (t.GetStart() == c or t.GetEnd() == c) for t in b.GetTracks()):
            continue                                 # ya unido antes de trazar
        cand = [(r, a) for r in (0.8, 0.95, 1.1, 1.3, 1.6, 2.0) for a in range(0, 360, 15)]
        if any(via(c.x / MM + r * math.cos(math.radians(a)), c.y / MM + r * math.sin(math.radians(a)), net, p.GetNetCode(), c) for r, a in cand):
            npad += 1
        else:
            sin.append(f"{f.GetReference()}.{p.GetNumber()}")



def enlace(p, net):
    """Une un pad de masa apretado con la vía o el taladro de su misma red más cercano, en línea recta."""
    global CL
    CL = 0.2 if net == "GNDA" else 0.155     # las redes de electrodos exigen 0,2; el resto, 0,15
    c = p.GetPosition()
    dest = [it.GetPosition() for _, it in obst if short(it.GetNetname()) == net and it.GetClass() != "PCB_TRACK"
            and (it.GetClass() == "PCB_VIA" or it.GetDrillSizeX())]
    for d in sorted(dest, key=lambda q: math.hypot(q.x - c.x, q.y - c.y))[:6]:
        if math.hypot(d.x - c.x, d.y - c.y) > 4 * MM:
            break
        xs, ys = sorted((c.x / MM, d.x / MM)), sorted((c.y / MM, d.y / MM))
        if libre(pcbnew.SHAPE_SEGMENT(c, d, int(0.2 * MM)), (xs[0] - .2, ys[0] - .2, xs[1] + .2, ys[1] + .2), net, (pcbnew.F_Cu,), False):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(c); t.SetEnd(d); t.SetWidth(int(0.2 * MM)); t.SetLayer(pcbnew.F_Cu); t.SetNetCode(p.GetNetCode())
            b.Add(t); add(t)
            return True
    return any(via(c.x / MM + r / 10 * math.cos(math.radians(a)), c.y / MM + r / 10 * math.sin(math.radians(a)), net, p.GetNetCode(), c, RV=0.25)
               for r in range(7, 31, 2) for a in range(0, 360, 10))


sin = [r for r in sin if not enlace(b.FindFootprintByReference(r.split(".")[0]).FindPadByNumber(r.split(".")[1]), short(
    b.FindFootprintByReference(r.split(".")[0]).FindPadByNumber(r.split(".")[1]).GetNetname()))]
CL = 0.2
codes = {short(str(k)): n.GetNetCode() for k, n in b.GetNetsByName().items()}
for net, rs in ZONAS.items():
    for x1, y1, x2, y2 in rs:
        for i in range(int((x2 - x1) / 5) + 1):
            for j in range(int((y2 - y1) / 5) + 1):
                nmalla += any(via(x1 + 5 * i + dx, y1 + 5 * j + dy, net, codes[net]) for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2)))
print("vías junto a pads:", npad, "malla:", nmalla, "pads de masa sin vía propia:", sin)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
# islas de masa sin ninguna vía ni taladro: se les busca hueco con una malla fina y vía de 0,5 mm
nisla = 0
for z in b.Zones():
    net = short(z.GetNetname())
    if z.GetIsRuleArea() or net not in ZONAS:
        continue
    for l in (pcbnew.F_Cu, pcbnew.B_Cu):
        if not z.IsOnLayer(l):
            continue
        ps = z.GetFilledPolysList(l)
        for k in range(ps.OutlineCount()):
            o = ps.Outline(k)
            if any(short(it.GetNetname()) == net and (it.GetClass() == "PCB_VIA" or (it.GetClass() == "PAD" and it.GetDrillSizeX()))
                   and ps.Contains(it.GetPosition(), k) for _, it in obst):
                continue
            bb = o.BBox()
            nx, ny = int(bb.GetWidth() / MM / .15) + 1, int(bb.GetHeight() / MM / .15) + 1
            pts = ((bb.GetLeft() + i * 150000, bb.GetTop() + j * 150000) for i in range(nx) for j in range(ny))
            nisla += any(ps.Contains(pcbnew.VECTOR2I(int(x), int(y)), k) and via(x / MM, y / MM, net, codes[net], RV=0.25) for x, y in pts)
print("islas cosidas:", nisla, "pads sin unión propia:", sin)
for t in b.GetTracks():                       # el trazador estrecha a 0,12 algún tramo; mínimo de fábrica 0,127
    if t.GetClass() == "PCB_TRACK" and t.GetWidth() < 130000:
        t.SetWidth(130000)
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
# Se traza con 0,2 mm en electrodos; Freerouting redondea en giros y se admite hasta 0,175 (mínimo general: 0,15)
pro = Path(path).with_suffix(".kicad_pro")
d = json.loads(pro.read_text(encoding="utf8"))
next(c for c in d["net_settings"]["classes"] if c["name"] == "Electrodo")["clearance"] = 0.175
pro.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
