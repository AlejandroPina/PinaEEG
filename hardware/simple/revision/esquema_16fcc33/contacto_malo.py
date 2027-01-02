"""SW2 con resistencia de contacto alta (Rc en serie con R2 y con R3). 400 casos por fila. python contacto_malo.py <V>"""
import sys,numpy as np
from casos import S,P,out
from arranque2 import simula
v=float(sys.argv[1])
for rc in (0,100,1e3,1e4,3e4,1e5):
    d=S(); d['rs']=d['rs']+rc; d['rd']=d['rd']+rc
    out(f"{v} V Rc {rc:.0f} ohm, pulsa 500 ms",simula(400,.53,vemf=v,boton=P(.003,.503),**d)) if v==5.1 and rc in(0,1e4) else None
    out(f"{v} V Rc {rc:.0f} ohm, pulsa 60 ms",simula(400,.09,vemf=v,boton=P(.003,.063),**d))
    d['rd']=249e3*1.001+rc+0*d['rd']
    out(f"{v} V Rc {rc:.0f} ohm, reintento 1 s",simula(400,.09,vemf=v,vcs0=v*np.exp(-1/(d['rd']*470e-9*1.2)),boton=P(.003,.063),**d))
