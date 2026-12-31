import sys, numpy as np
from itertools import product
from corte_propuesto import simula
rng=np.random.default_rng(7)
def tol(n):
    r=lambda v,p:v*rng.uniform(1-p,1+p,n); k=rng.random(n)
    vp=.396+.008*k; vm=np.maximum(.387,vp-rng.uniform(.004,.012,n))
    return dict(r5=r(178e3,.001),r6=r(10e3,.001),rf=r(259e3,.001),rs=r(240e3,.01),rd=r(1e6,.05),cs=r(470e-9,.2),c1=r(100e-9,.2),r1=r(10e3,.01),
        vitp=vp,vitm=vm,ibias=rng.uniform(-25e-9,25e-9,n),r7=r(130e3,.001),r8=r(10e3,.001),vpre=5.32*rng.uniform(.986,1.014,n),
        cpre=rng.uniform(20e-6,45e-6,n),cav=rng.uniform(15e-6,35e-6,n),iav=rng.uniform(10e-3,20e-3,n),rbat=rng.uniform(.15,.45,n))
def rebote(t0,t1,n):  # cierre en t0 y apertura en t1, 10 ms de rebote al azar en cada flanco
    m=rng.random((n,200))<.5
    def b(t):
        if t<t0 or t>=t1+10e-3: return 0.
        if t<t0+10e-3: return m[:,int((t-t0)/.1e-3)%100]
        if t<t1: return 1.
        return m[:,100+int((t-t1)/.1e-3)%100]
    return b
def di(t,r,ok): print(f"{t}: {int(ok.sum())}/{len(ok)} bien; cortes {r['cortes'].min():.0f}-{r['cortes'].max():.0f}, arranques {r['arr'].min():.0f}-{r['arr'].max():.0f}, PRE max {r['pmax'].max():.2f}, AVDD max {r['amax'].max():.2f}, ms>5,5 {r['t55'].max():.2f}",flush=True)
q=sys.argv[1]; N=400
if q=='arranque':
    for v in (4.6,4.7,4.8,4.9,5.0,5.6,6.4):
        r=simula(N,.12,vemf=v,boton=rebote(5e-3,60e-3,N),**tol(N)); di(f"arranque con rebote y tolerancias, pila {v} V",r,r['en'])
if q=='rapidas':
    for dur in (1e-3,2e-3,5e-3,20e-3):
        b=lambda t,d=dur:float((t%.05)<d) if t<.2 else 0.
        r=simula(N,.26,vemf=5.6,boton=b,**tol(N)); di(f"4 pulsaciones de {dur*1e3:.0f} ms cada 50 ms, 5,6 V",r,r['en'])
    for f in (1.,.75,.5,.25):
        r=simula(N,.1,vemf=5.6,vcs0=5.2*f,boton=rebote(5e-3,60e-3,N),**tol(N)); di(f"condensador de START ya cargado al {f*100:.0f} %",r,r['en'])
if q=='radio':
    for v in (4.8,4.9,5.0,5.1,5.2):
        for d in (.5e-3,2e-3,10e-3):
            R=lambda t,d=d:.38 if t>.02 and ((t-.02)%.03)<d else 0.
            r=simula(N,.12,vemf=v,radio=R,enc0=1,**tol(N)); di(f"radio 0,5 A durante {d*1e3} ms, pila {v} V",r,r['en'])
if q=='fallos':
    for nom,k in (('U4 corto',dict(u4=1)),('FB abierta',dict(fb=1)),('VIN-VOUT corto',dict(vv=1)),('FB+U4',dict(fb=1,u4=1)),('VIN-VOUT+U4',dict(vv=1,u4=1))):
        for v in (4.9,5.6,6.4):
            T=tol(N); r=simula(N,.08,vemf=v,enc0=1,t_fallo=5e-3,imax=rng.uniform(.05,2.5,N),**k,**T); di(f"en marcha, {nom}, {v} V",r,r['amax']<5.5)
            print('      siguen encendidos',int(r['en'].sum()),' PRE final max',round(r['pre'].max(),2),' AVDD final max',round(r['av'].max(),2))
if q=='fallos2':
    for nom,k in (('U4 corto',dict(u4=1)),('FB abierta',dict(fb=1)),('VIN-VOUT corto',dict(vv=1)),('FB+U4',dict(fb=1,u4=1))):
        for v in (4.9,5.6,6.4):
            r=simula(N,.3,vemf=v,boton=lambda t:float(t>.005),imax=rng.uniform(.05,2.5,N),**k,**tol(N)); di(f"averia previa y START retenido, {nom}, {v} V",r,r['amax']<5.5)
if q=='pilas':
    for g in (.05e-3,.2e-3,.5e-3,1e-3,2e-3,10e-3,50e-3,.3):
      for ci in (0,1):
        r=simula(N,.06+g,vemf=5.6,enc0=1,bat=lambda t,g=g:float(not .01<t<.01+g),ciego=ci,**tol(N)); print(f"pilas fuera {g*1e3} ms, supervisor {'abierto' if ci else 'bajo'} 450 us: encendidos {int(r['en'].sum())}/{N}, arranques sin pulsar {r['arr'].max():.0f}, AVDD max {r['amax'].max():.2f}",flush=True)
    r=simula(N,.02,vemf=5.6,enc0=1,fb=1,t_fallo=1e-3,**tol(N))
    for ci in (0,1):
        r=simula(N,.5,vemf=6.4,fb=1,bat=lambda t:float(not .05<t<.3),enc0=1,ciego=ci,**tol(N)); di(f"disparo por FB, quitar pilas 250 ms y reponer, ciego={ci}",r,~r['en'])
    for ci in (0,1):
        r=simula(N,.05,vemf=6.4,bat=lambda t:float(t>.02 or t<1e-6),ciego=ci,**tol(N)); di(f"apagado, reposicion, ciego={ci}",r,~r['en'])
if q=='recarga':
    for w in (.2,.5,1.,2.):   # equipo apagado tras un corte; START apretado 1 s, soltado w s y vuelto a pulsar
        T=tol(N); q1=5.6*(1e6/1.24e6)*np.exp(-w/(T['rd']*T['cs']))
        r=simula(N,.12,vemf=5.6,vcs0=q1,boton=rebote(5e-3,.09,N),**T); di(f"nueva pulsacion {w} s despues de soltar, 5,6 V",r,r['en'])
        r=simula(N,.12,vemf=4.9,vcs0=q1*4.9/5.6,boton=rebote(5e-3,.09,N),**T); di(f"nueva pulsacion {w} s despues de soltar, 4,9 V",r,r['en'])
if q=='retenido':
    T=tol(N); r=simula(N,1.,vemf=6.4,boton=lambda t:float(t>.005),fb=1,t_fallo=.3,dt=4e-6,imax=rng.uniform(.05,2.5,N),**T); di("START retenido 1 s, FB abierta a los 0,3 s, 6,4 V",r,~r['en'])
