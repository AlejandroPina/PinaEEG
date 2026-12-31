"""PinaEEG Simple. Ejecutar con Python 3 junto a los dos CSV."""
from pathlib import Path
from itertools import product
from csv import DictReader
from collections import Counter

root = Path(__file__).parent
def read(name):
    with (root/name).open(encoding="utf-8") as file:
        return list(DictReader(file,delimiter=";"))

alloc = read("esp32.csv")
assert sorted(int(row["pad"]) for row in alloc)==list(range(1,42))
gpios = [int(row["gpio"]) for row in alloc if row["gpio"]]
assert len(gpios)==len(set(gpios))
assert all(row["uso"]=="NC" for row in alloc if row["gpio"] in ("35","36","37"))
bom = read("recuento.csv")
total = Counter()
for row in bom:
    assert int(row["cantidad"])>0
    total[row["bloque"]] += int(row["cantidad"])
print(dict(total))
print("Sin SD",sum(total.values())-total["SD"],"Con SD",sum(total.values()))

def threshold(vref, rt, rb, rf, rp, ibias, sink, vol):
    # Corrientes positivas hacia las entradas de los dispositivos.
    if vol is not None:
        return vref+rt*(vref/rb+ibias+(vref-vol)/rf)
    return vref+(vref/rb+ibias+sink*rp/(rf+rp))/(1/rt+1/(rf+rp))

for up in (True, False):
    limits = []
    for vref,a,b,c,d,ibias,sink,vol in product(
        (.396,.404) if up else (.387,.400),
        (.999,1.001),(.999,1.001),(.99,1.01),(.99,1.01),
        (-25e-9,25e-9),(-1.5e-6,1.5e-6),(0,.25) if up else (None,)):
        limits.append(threshold(vref,118000*a,10000*b,1e6*c,10000*d,ibias,sink,vol))
    typical = threshold(.4 if up else .3945,118000,10000,1e6,10000,0,0,0 if up else None)
    print("Subida" if up else "Bajada",min(limits),typical,max(limits))
    if up:
        restart = min(limits)
    else:
        print("Separacion conservadora", restart-max(limits))
        assert min(limits)>4.3
for volts in (5.25,6.4):
    print("uA por tramos a",volts,[round(volts*1e6/(68000*.999*n),2) for n in (1,2,3)])

pressed = [ref + (ref/(10000*b)+ib)/(1/(118000*a)+1/(1e6*c))
           for ref,a,b,c,ib in product((.396,.404),(.999,1.001),(.999,1.001),(.99,1.01),(-25e-9,25e-9))]
print("Arranque pulsado",min(pressed),max(pressed))
assert max(pressed)<4.8
print("R mantenida pulsada, corte mínimo",.387+(.387/10010-25e-9)/(1/117882+1/990000))
print("VOZ parcial",39e3*1.01*10e-6,"V, carga máxima resistiva",3.6/(39000*.99)*1e6,"uA")
