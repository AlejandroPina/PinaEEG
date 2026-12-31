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

# Estimación estática. Ver hipótesis en proteccion.md.
def report(label, values):
    print(label, round(min(values), 5), round(max(values), 5))
    return min(values),max(values)

tol = (.999, 1.001)
res = (.99, 1.01)
start, hold, release, off = [], [], [], []
for a,b,c,d,e,f,ib in product(tol,tol,tol,res,res,res,(-25e-9,25e-9)):
    rt,rb,rf,rp,rs,rn = 178000*a,10000*b,249000*c,10000*d,20000*e,10000*f
    for v in (.396,.404):
        start.append(v+(v/rb+ib)/(1/rt+1/(rf+rs)))
        for vol in (0,.25):
            off.append(v+rt*(v/rb+ib+(v-vol)/(rf+rn)))
    for v in (.387,.400):
        hold.append(v+(v/rb+ib)/(1/rt+1/(rf+rs)))
        for sink in (-1.8e-6,1.8e-6):
            release.append(v+(v/rb+ib+sink*rp/(rf+rn+rp))/(1/rt+1/(rf+rn+rp)))
report("Arranque START",start)
report("Corte con START",hold)
report("Corte en marcha",release)
report("Rearme sin pulsar",off)
assert min(off)>6.4 and max(start)<4.8 and min(release)>4.3
raw = [v*(1+130000*a/(20000*b))+130000*a*i
       for v,a,b,i in product((.792,.808),tol,tol,(-100e-9,100e-9))]
report("PRE6",raw)
print("IN mínimo a 20 mA",min(raw)-4.7*1.01*.020)
assert min(raw)-4.7*1.01*.020>5.5
trip = [v*(1+150000*a/(10000*b))+150000*a*i
        for v,a,b,i in product((.396,.404),tol,tol,(-15e-9,15e-9))]
report("OUTB",trip)
assert min(trip)>max(raw)
for volts in (5.25,6.4,max(trip),12):
    print("uA por tramos a",volts,[round(volts*1e6/(68000*.999*n),2) for n in (1,2,3)])
print("VOZ parcial",39e3*1.01*10e-6,"V, carga máxima resistiva",3.6/(39000*.99)*1e6,"uA")
