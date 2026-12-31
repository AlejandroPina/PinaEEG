"""Apagado enclavado (OUTB inactiva): quitar pilas d segundos y reponer. python reinsercion.py V C1nF d"""
import sys,numpy as np
from casos import S,N
from arranque2 import simula
v,c=float(sys.argv[1]),float(sys.argv[2])*1e-9
for d in (float(sys.argv[3]),):
    for cg in (0,1):
        # enc0=0 con pilas estables = estado enclavado apagado
        x=simula(N,d+.03,vemf=v,ciego=cg,bat=lambda t:0. if .003<=t<.003+d else 1.,**S(c1=c*np.random.default_rng(5).uniform(.8,1.2,N)))
        print(f"tras corte, {v} V C1 {sys.argv[2]} nF, sin pilas {1e3*d:.0f} ms, salidas abiertas al encender {cg}: encendidos {int(x['en'].sum())}, arranques breves {int((x['arr']>0).sum())}",flush=True)
