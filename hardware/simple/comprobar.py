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
# KCL en UV. La fuga positiva extrae corriente. RUN alto incluye R1.
for state in ("pulso inicial", "marcha", "rearme", "alternativa NA retenido"):
    low = state.startswith("rearme") or state=="pulso inicial"
    thresholds = (.396,.404) if low else (.387,.400)
    values = []
    for a,b,c,d,e,f in product(tol,tol,tol,res,tol,res):
        rt,rb,rf,rp,rs,rd = 178000*a,10000*b,259000*c,10000*d,240000*e,1e6*f
        gs = 1/rs if state=="pulso inicial" else 1/(rs+rd) if "retenido" in state else 0
        for v,leak,vol,load in product(thresholds,(-325e-9,325e-9),(0,.25),(-1.8e-6,1.8e-6)):
            i = v/rb+leak
            conductance = 1/rt+gs
            if low:
                i += (v-vol)/rf
            else:
                i += load*rp/(rf+rp)
                conductance += 1/(rf+rp)
            values.append(v+i/conductance)
    report(state,values)
    if state=="marcha":
        assert min(values)>4.399
    if state=="rearme":
        assert min(values)>6.4
print("Descarga C57 tau máxima supuesta (s)",249000*1.001*470e-9*1.2)
adc = [6.4*6.2*b/(33*a+6.2*b) for a,b in product(tol,tol)]
report("ADC a 6.4 V",adc)
print("Tau ADC ms",33*6.2/39.2*.1)
raw = [v*(1+113000*a/(20000*b))+113000*a*i
       for v,a,b,i in product((.792,.808),tol,tol,(-100e-9,100e-9))]
report("VPRE",raw)
print("IN mínimo a 20 mA",min(raw)-4.7*1.01*.020)
assert min(raw)-4.7*1.01*.020>5.0
trip = [v*(1+130000*a/(10000*b))+130000*a*i
        for v,a,b,i in product((.396,.404),tol,tol,(-15e-9,15e-9))]
report("OUTB",trip)
assert min(trip)>max(raw)
for volts in (5.25,6.4,max(trip),12):
    print("uA por tramos a",volts,[round(volts*1e6/(68000*.999*n),2) for n in (1,2,3)])
print("VOZ parcial",39e3*1.01*10e-6,"V, carga máxima resistiva",3.6/(39000*.99)*1e6,"uA")
