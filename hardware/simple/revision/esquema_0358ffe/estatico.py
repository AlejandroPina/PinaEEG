"""Umbrales estáticos con SW2 puenteado NO-NC y con C57 en corto. Esquinas."""
from itertools import product
t=(.999,1.001)
def f(vs,gx,runlow):
    o=[]
    for a,b,c,d,e in product(t,t,t,t,t):
        r5,r6,rf,rs,rd=178e3*a,1e4*b,259e3*c,240e3*d,249e3*e; g={'puente':1/(rs+rd),'c57':1/rs,'sano':0}[gx]
        for v,l,vol in product(vs,(-325e-9,325e-9),(0,.25)):
            if runlow: o.append(v+(v/r6+l+(v-vol)/rf)/(1/r5+g))
            else: o.append(v+(v/r6+l)/(1/r5+g+1/(rf+1e4)))
    return f"{min(o):.3f}-{max(o):.3f} V"
for g in ('sano','puente','c57'): print(g,'rearme desde apagado',f((.396,.404),g,1),'| corte en marcha',f((.387,.400),g,0))
# caida de pilas con 0,55 ohm y radio 0,4 A
v=4.9
for _ in range(50): v=4.9-.55*((3.3*.52/.85+5.32*.015/.8)/v)
print('VBAT estatica a 4,9 V, 0,55 ohm, 0,52 A en 3V3:',round(v,3))
