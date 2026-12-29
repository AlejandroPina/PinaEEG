"""Comprueba en la placa lo que piden los planos y no mira el DRC (ejecutar con el Python de KiCad).

- J3, Hirose DM3AT-SF-PEJM5 (catálogo DM3, p. 3): cuatro zonas sin cobre de señal en la cara superior.
- J1, GCT USB4105 rev. B4: borde de placa a 2,60 mm de los anclajes delanteros.
- U9, ESP32-S3-WROOM-1 v1.8, fig. 11-1: 6 mm de antena sin cobre en ninguna capa.
"""
import math
import sys
from pathlib import Path
import pcbnew

MM = 1e6
b = pcbnew.LoadBoard(str(Path(__file__).resolve().parent.parent / "PinaEEG.kicad_pcb"))
fallos = []


def zona(ref, x0, y0, x1, y1):
    f = b.FindFootprintByReference(ref)
    a = f.GetOrientationDegrees()
    co, se = math.cos(math.radians(a)), math.sin(math.radians(a))
    c = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        c.Append(f.GetPosition() + pcbnew.VECTOR2I(int((x * co + y * se) * MM), int((y * co - x * se) * MM)))
    c.SetClosed(True)
    z = pcbnew.SHAPE_POLY_SET(c)
    for p in f.Pads():   # la patilla propia no cuenta: el plano la dibuja dentro de la zona
        if p.IsOnLayer(pcbnew.F_Cu):
            z.BooleanSubtract(pcbnew.SHAPE_POLY_SET(p.GetEffectivePolygon(pcbnew.F_Cu)))
    return z


def cobre(poly, capas):
    """Redes con cobre dentro del polígono: {(red, tipo, capa): nº}."""
    r = {}
    objetos = [(t, "via" if t.Type() == pcbnew.PCB_VIA_T else "pista") for t in b.GetTracks()]
    objetos += [(p, "pad " + p.GetParentFootprint().GetReference()) for p in b.GetPads()]
    for o, tipo in objetos:
        for l in capas:
            if o.IsOnLayer(l) and poly.Collide(o.GetEffectiveShape(l), 0):
                k = (o.GetNetname(), tipo, b.GetLayerName(l))
                r[k] = r.get(k, 0) + 1
    for z in b.Zones():
        for l in capas:
            if not z.GetIsRuleArea() and z.IsOnLayer(l):
                s = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l))
                s.BooleanIntersection(poly)
                if s.Area() / MM**2 > 0.01:
                    r[(z.GetNetname(), "relleno", b.GetLayerName(l))] = round(s.Area() / MM**2, 1)
    return r


# Origen del plano: centro del contacto 1 y borde interior de los contactos -> (2,775; -7,125) en la huella
for n, z in {"izquierda": (-7.225, -7.275, -6.475, 0.775), "lateral": (-6.125, -1.425, -5.425, 6.175),
             "central": (-5.425, -2.725, 3.275, -1.125), "boca": (2.925, 6.975, 5.475, 8.325)}.items():
    r = {k: v for k, v in cobre(zona("J3", *z), [pcbnew.F_Cu]).items() if k[1] != "pad J3"}
    print("J3", n, r or "libre")
    fallos += [("J3", n, k) for k in r if k[0] != "GND"]   # la carcasa ya va a GND: el relleno GND no puede cortocircuitar

e = b.GetBoardEdgesBoundingBox()
f = b.FindFootprintByReference("J1")
ys = [p.GetPosition() for p in f.Pads() if p.GetNumber() == "SH" and abs(p.GetDrillSize().y / MM - 1.4) < 0.01]
d = min(min(p.x - e.GetLeft(), e.GetRight() - p.x, p.y - e.GetTop(), e.GetBottom() - p.y) for p in ys) / MM
print(f"J1 anclajes delanteros a {d:.2f} mm del borde (plano 2,60; el contorno incluye el trazo)")
if abs(d - 2.60) > 0.3:
    fallos.append(("J1", "borde", round(d, 2)))

r = cobre(zona("U9", -9, -12.75, 9, -6.75), list(b.GetEnabledLayers().CuStack()))
print("U9 antena", r or "libre")
fallos += [("U9", "antena", k) for k in r]
print("CONECTORES:", "FALLO " + str(fallos) if fallos else "correcto")
sys.exit(bool(fallos))
