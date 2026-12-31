"""Interrupción breve en marcha con 6,4 V. python pilas64.py C1nF"""
import sys,numpy as np
from casos import S,N
from arranque2 import simula
c=float(sys.argv[1])*1e-9
for d in (.0005,.001,.002,.005,.02):
    x=simula(N,d+.045,vemf=6.4,enc0=1,bat=lambda t:0. if .005<=t<.005+d else 1.,**S(c1=c*np.random.default_rng(5).uniform(.8,1.2,N)))
    print(f"6.4 V C1 {sys.argv[1]} nF corte {1e3*d:.1f} ms: encendidos {int(x['en'].sum())}, rearrancan {int((x['arr']>0).sum())}",flush=True)
