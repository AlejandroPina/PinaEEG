"""Comprueba que cada señal corre sobre su propia masa. El DRC de KiCad no lo mira.

Uso (Python de KiCad): python revisar_masas.py <placa.kicad_pcb>
Falla si una pista de señal pasa más de 0,5 mm fuera de la masa que le corresponde.
"""
import sys
from collections import defaultdict

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
masa = {z.GetZoneName(): z.Outline() for z in b.Zones() if z.GetZoneName() in ("DIGITAL", "ANALOGICO", "EXTERNO") and z.IsOnLayer(pcbnew.In1_Cu)}
assert len(masa) == 3, "faltan planos de masa"
ANA = ("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E_", "IN", "SRB2", "BIAS", "VCAP", "VREFP", "+5VA")
EXT = {"VBUS_IN", "VBUS_USB", "CC1", "CC2", "USB_DP", "USB_DN", "ISO_3V3_1", "ISO_UDP", "ISO_UDN"}
CRUZAN = {"V5P3_F"}      # alimentación del regulador analógico: tiene que pasar de un lado a otro
fuera, total = defaultdict(float), set()
for t in b.GetTracks():
    n = t.GetNetname().split("/")[-1]
    if t.GetClass() != "PCB_TRACK" or n.startswith("GND") or not n:
        continue
    total.add(n)
    zona = masa["EXTERNO" if n in EXT else "ANALOGICO" if n.startswith(ANA) else "DIGITAL"]
    a, z, k = t.GetStart(), t.GetEnd(), max(1, int(t.GetLength() / 1e5))
    mal = sum(not zona.Contains(pcbnew.VECTOR2I(int(a.x + (z.x - a.x) * i / k), int(a.y + (z.y - a.y) * i / k))) for i in range(k + 1))
    fuera[n] += t.GetLength() / 1e6 * mal / (k + 1)
malas = {n: round(v, 1) for n, v in fuera.items() if v > 0.5 and n not in CRUZAN}
print("redes revisadas:", len(total), "| cruce previsto:", {n: round(fuera[n], 1) for n in CRUZAN}, "| fuera de su masa (mm):", malas)
sys.exit(1 if malas else 0)
