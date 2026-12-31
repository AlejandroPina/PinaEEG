"""Validación estructural. Uso: python3 revisar_redes.py full.xml"""
from pathlib import Path
from collections import defaultdict
import csv, sys, xml.etree.ElementTree as ET

doc = ET.parse(sys.argv[1])
components = {c.get("ref"):c for c in doc.findall("components/comp")}
nets = {}
groups = defaultdict(set)
for net in doc.findall("nets/net"):
    for node in net.findall("node"):
        pin = node.get("ref")+"."+node.get("pin")
        assert pin not in nets, pin
        nets[pin] = net.get("name")
        groups[nets[pin]].add(pin)
assert len(nets)==589 and len(components)==190
assert all(len(pins)>1 or name.startswith("unconnected") for name,pins in groups.items())
def group(pin):
    return groups[nets[pin]]
def name(pin):
    return nets[pin].split("/")[-1]
def same(*pins):
    assert set(pins)<=group(pins[0]),pins

for idx in range(13):
    j="J"+str(idx+2)
    r1,r2,r3=["R"+str(15+idx*3+i) for i in range(3)]
    for ref in (r1,r2,r3):
        assert components[ref].findtext("value")=="68k"
    assert group(j+".1")=={j+".1",r1+".1"}
    assert group(r1+".2")=={r1+".2",r2+".1"}
    esd="D"+str(2+idx//4)+"."+str((1,2,4,5)[idx%4])
    assert group(r2+".2")=={r2+".2",esd,r3+".1"}
    dest = "U6."+str(15-2*idx) if idx<8 else ["SW3.3","SW4.3","SW5.3","U5.3","U6.63"][idx-8]
    same(r3+".2",dest)
for i in range(8):
    same("C"+str(18+i)+".1","U6."+str(15-2*i))
    same("C"+str(18+i)+".2","U6."+str(16-2*i),"SW"+str(3+i)+".2" if i<3 else "R54.2")
same("U5.1","U5.4","R54.1")
same("R54.2","SW3.1","SW4.1","SW5.1")
same("U6.61","R55.2","C17.2")
same("U6.63","R55.1","C17.1")
for gpio,entry,exit_pin,ads in [(20,2,18,40),(19,4,16,34),(18,6,14,39),(7,8,12,38),(5,11,9,36),(6,13,7,35)]:
    same(f"U7.{gpio}",f"U8.{entry}")
    same(f"U8.{exit_pin}",f"U6.{ads}")
same("U7.12","U8.1","U8.19")
same("U7.21","U6.43")
same("U7.4","U6.47")
same("U4.5","U5.5",*[f"U6.{i}" for i in (19,21,22,54,56,59)])
same("L1.2","U6.48","U6.50","U7.2","U8.20","U9.14","U9.16")
same("J16.A6","J16.B6","D6.1","D6.6","R85.1")
same("J16.A7","J16.B7","D6.3","D6.4","R86.1")
for i,pin in enumerate([7,6,10,11]):
    same("U9."+str(pin),"R"+str(85+i)+(".2" if i<2 else ".1"))
same("R87.2","U7.14")
same("R88.2","U7.13")
pc={"J16","D6","R83","R84","R85","R86","C53","C54"}
for pin,net in nets.items():
    ref,pad=pin.split(".")
    if ref in pc or (ref=="U9" and int(pad)<=8):
        for other in groups[net]:
            r,k=other.split(".")
            assert r in pc or (r=="U9" and int(k)<=8), (pin,other)
with (Path(__file__).parent/"esp32.csv").open() as f:
    for row in csv.DictReader(f,delimiter=";"):
        actual=name("U7."+row["pad"])
        assert actual==row["uso"] or (row["uso"]=="NC" and actual.startswith("unconnected")), row
assembled=[ref for ref,c in components.items() if not ref.startswith("TP") and c.find("property[@name='dnp']") is None]
assert len(assembled)==186
print(len(components),"símbolos,",len(nets),"patillas,",len(groups),"redes incluyendo NC,",len(assembled),"piezas.")
