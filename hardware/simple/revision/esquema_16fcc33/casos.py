"""Casos adicionales sobre 0358ffe. python casos.py <grupo>. Contacto: 1 NO, 0 NC, -1 abierto, 2 NO+NC puenteados."""
import sys, numpy as np
from arranque2 import simula
N=400
def S(sem=1,n=N,**k):
    g=np.random.default_rng(sem); u=lambda a,b:g.uniform(a,b,n)
    d=dict(rbat=u(.15,.45),r5=178e3*u(.999,1.001),r6=1e4*u(.999,1.001),rf=259e3*u(.999,1.001),rs=240e3*u(.999,1.001),
      rd=249e3*u(.999,1.001),cs=470e-9*u(.8,1.2),c1=150e-9*u(.8,1.2),r1=1e4*u(.99,1.01),vitp=u(.396,.404),
      ibias=u(-325e-9,325e-9),r7=130e3*u(.999,1.001),r8=1e4*u(.999,1.001),vpre=u(5.247,5.394))
    d['vitm']=np.clip(d['vitp']-u(.002,.012),.387,.400); d.update(k); return d
def P(t0,t1,reb=True,puente=0):
    def b(t):
        for a,v,w in ((t0,0,1),(t1,1,0)):
            if a<=t<a+.0002+.01*reb:
                if t<a+.0002: return 2 if puente else -1
                return w if (int((t-a)/.0007)%2==0) else (2 if puente else -1)
        return 1 if t0<=t<t1 else 0
    return b
def out(txt,x): print(f"{txt:62} enc {int(x['en'].sum()):3} limpio {int((x['en']&(x['arr']==1)&(x['cortes']==0)).sum()):3} arr {int(x['arr'].min())}-{int(x['arr'].max())} cortes {int(x['cortes'].min())}-{int(x['cortes'].max())} AV {x['amax'].max():.2f} VPRE {x['pmax'].max():.2f} ms>5,5 {x['t55'].max():.1f}",flush=True)
g=sys.argv[1] if __name__=='__main__' else ''
if g=='arr':
    for v in (4.7,4.8,4.9,5.1,5.6,6.4):
        for t1 in (.004,.015,.045,.3): out(f"arranque {v} V, pulsa {1e3*(t1-.003):.0f} ms, rebote 10 ms",simula(N,t1+.03,vemf=v,boton=P(.003,t1),**S()))
if g=='c49':
    for rb in (.15,.35,.55):
        for il in (0,.4):
            for bt,tx in ((P(.003,.025,False),'suelta'),(P(.003,9,False),'retenido')):
                out(f"4,9 V R {rb} radio {il} {tx}",simula(N,.045,vemf=4.9,boton=bt,radio=lambda t:il*(.030<t<.032),**S(rbat=rb)))
if g=='puente':
    for v in (4.9,5.6,6.0,6.4):
        out(f"SW2 NO-NC puenteado, {v} V, sin averia, desde apagado",simula(N,.3,vemf=v,boton=lambda t:2,**S()))
        out(f"idem con C57 ya cargado (regimen)",simula(N,.3,vemf=v,vcs0=v*.5,boton=lambda t:2,**S()))
        out(f"idem en marcha, FB abierta",simula(N,.3,vemf=v,vcs0=v*.5,enc0=1,t_fallo=.005,fb=1,boton=lambda t:2,**S()))
if g=='c57':
    for v in (4.9,5.6,6.4):
        out(f"C57 en corto, {v} V, reposo",simula(N,.05,vemf=v,boton=lambda t:0,**S(cs=1e3)))
        out(f"C57 en corto, {v} V, pulsa 40 ms y suelta",simula(N,.09,vemf=v,boton=P(.003,.043),**S(cs=1e3)))
        out(f"C57 en corto, {v} V, FB abierta, retenido 0,3 s",simula(N,.3,vemf=v,fb=1,boton=P(.003,9),**S(cs=1e3)))
        out(f"C57 sano, {v} V, FB abierta, retenido 0,3 s",simula(N,.3,vemf=v,fb=1,boton=P(.003,9),**S()))
        out(f"C57 sano, {v} V, FB+U4, retenido 0,3 s",simula(N,.3,vemf=v,fb=1,u4=1,boton=P(.003,9),**S()))
if g=='fallo':
    for v in (4.9,5.6,6.4):
        for c in (100e-9,150e-9,220e-9):
            for nm,f in (('FB',dict(fb=1)),('U4',dict(u4=1)),('FB+U4',dict(fb=1,u4=1)),('VV',dict(vv=1))):
                out(f"{nm} en marcha {v} V C1 {c*1e9:.0f} nF",simula(N,.08,vemf=v,enc0=1,t_fallo=.005,**f,**S(c1=c*np.random.default_rng(5).uniform(.8,1.2,N))))
if g=='pilas':
    for v in (5.1,5.6,6.4):
        for c in (100e-9,150e-9,220e-9):
            for d in (.0005,.001,.002,.005,.02,.1):
                for cg in (0,1):
                    x=simula(N,d+.06,vemf=v,enc0=1,ciego=cg,bat=lambda t:0. if .005<=t<.005+d else 1.,**S(c1=c*np.random.default_rng(5).uniform(.8,1.2,N)))
                    print(f"{v} V C1 {c*1e9:.0f} nF corte {1e3*d:.1f} ms ciego {cg}: encendido {int(x['en'].sum())}, rearrancan solos {int((x['arr']>0).sum())}",flush=True)
if g=='largo':
    for v in (4.9,5.1,5.6,6.4):
        out(f"{v} V retenido 0,6 s y suelta",simula(N,.65,vemf=v,boton=P(.003,.6),**S()))
        for w in (.1,.3,1.):
            r=v*np.exp(-w/(249e3*470e-9*1.2)); out(f"{v} V reintento {w} s tras retencion larga",simula(N,.045,vemf=v,vcs0=r,boton=P(.003,.03),**S()))
