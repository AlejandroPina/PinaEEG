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
assert len(nets)==624 and len(components)==211
assert all(len(pins)>1 or name.startswith("unconnected") for name,pins in groups.items())
def group(pin):
    return groups[nets[pin]]
def name(pin):
    return nets[pin].split("/")[-1]
def same(*pins):
    assert set(pins)<=group(pins[0]),pins

same("U2.9","U2.1","U2.4","U2.5","U1.2","J1.2")
same("U1.1","R1.2","R4.1","U2.3","U3.14","U4.3")
same("U1.6","U1.3","C1.1","R3.2","C57.2","R4.2","R5.2","R6.1")
same("U1.4","R7.2","R8.1")
same("R2.1","Q1.2","Q2.2","R90.1","R5.1","U1.5")
same("SW2.3","R2.2")
same("SW2.1","R3.1")
same("SW2.2","C57.1")
same("U3.7","U3.8","R10.1","R7.1","R13.1")
same("U3.5","R10.2","R11.1")
same("R13.2","U4.1","D1.1")
same("U4.5","D1.2")
same("U9.12","U7.17","R89.1")
same("R89.2","U7.2")
same("U7.38","Q3.1","R91.1")
same("Q2.1","Q3.3","R90.2")
same("Q2.3","R92.1")
same("U7.39","R92.2","R93.1","C58.1")
same("R93.2","C58.2","Q3.2","R91.2","J1.2")
for ref,value in {"R93":"6.2k 0.1%","C1":"150n","R2":"240k 0.1%","R3":"249k 0.1%","R4":"259k 0.1%","R7":"130k 0.1%","R10":"113k 0.1%","U2":"TPS62162DSGR","C57":"470n"}.items():
    assert components[ref].findtext("value")==value,ref
with (Path(__file__).parent/"componentes.csv").open() as f:
    rows=list(csv.DictReader(f,delimiter=";"))
    assert len(rows)==len(components)
    assert {r["Ref"]:r["Valor"] for r in rows}=={k:v.findtext("value") for k,v in components.items()}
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
# Las dos caras de cada puente deben quedar en redes distintas.
assert len({nets[f"JP{i}.{j}"] for i in range(1,4) for j in (1,2)})==6
for i in range(1,4):
    assert components[f"JP{i}"].findtext("footprint")=="Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm"
for i in range(1,14):
    assert components[f"TP{i}"].findtext("footprint")=="TestPoint:TestPoint_Pad_D1.0mm"
for i,pin in enumerate(["U1.3","U1.1","U3.7","U4.1","U4.5","U2.6","J1.2","U5.5","U6.48","J1.2"],4):
    same(f"TP{i}.1",pin)
assert group("JP3.1")=={"JP3.1","U7.12"}
assert group("JP3.2")=={"JP3.2","R61.1","U8.1","U8.19"}
assert components["R61"].findtext("value")=="10k"
assert group("JP1.1")==set("JP1.1 U4.5 C15.1 D1.2 R14.1 TP8.1".split())
assert group("JP1.2")==set("JP1.2 U5.5 TP11.1 U6.19 U6.21 U6.22 U6.54 U6.56 U6.59".split()) | {f"C{i}.1" for i in (16,32,33,34,35,36,37,40,41,42,43)}
assert group("JP2.2")==set("JP2.2 R60.2 TP12.1 U6.48 U6.50 C38.1 C39.1 C44.1 C45.1".split())
same("U7.21","U6.43")
same("U7.4","U6.47")
same("JP1.2","U5.5",*[f"U6.{i}" for i in (19,21,22,54,56,59)])
same("L1.2","JP2.1","C4.1","C5.1","R61.2","U7.2","U8.20","U9.14","U9.16")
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
assembled=[ref for ref,c in components.items() if not ref.startswith(("TP","JP")) and c.find("property[@name='dnp']") is None]
assert len(assembled)==194
print(len(components),"símbolos,",len(nets),"patillas,",len(groups),"redes incluyendo NC,",len(assembled),"piezas.")
