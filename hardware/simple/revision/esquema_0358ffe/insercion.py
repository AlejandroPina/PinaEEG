"""Primera inserción de pilas: VBAT parte de 0 V, sin pulsar. Salidas del supervisor abiertas (ciego 1) o bajas (0) durante 450 us."""
import inspect, numpy as np, arranque2
from casos import S,N
src=inspect.getsource(arranque2.simula).replace('vb=vemf.copy()','vb=z.copy()').replace('uv=vb/r5/','uv=0*vb/r5/')
ns={'np':np}; exec(src,ns); sim=ns['simula']
for v in (4.9,5.6,6.4):
    for nm,f in (('sana',{}),('FB abierta',dict(fb=1)),('FB+U4',dict(fb=1,u4=1))):
        for cg in (0,1):
            x=sim(N,.012,vemf=v,ciego=cg,**f,**S())
            print(f"insercion {v} V {nm:10} ciego {cg}: encendidos {int(x['en'].sum())}, breves {int((x['arr']>0).sum())}, max arr {int(x['arr'].max())}, AVDD {x['amax'].max():.2f}, VPRE {x['pmax'].max():.2f}, ms>5,5 {x['t55'].max():.2f}",flush=True)
