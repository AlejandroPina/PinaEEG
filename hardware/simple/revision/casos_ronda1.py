from corte import sim  # casos: vuelo act prop arr mant barr barrp
import sys
def f(tag,**k):
    r=sim(**k); print(f"{tag:58} cortes={r['cortes']:3} arr={r['arr']:3} fin_on={r['en']!s:5} PREmax={r['pmax']:.2f} AVmax={r['avmax']:.2f} ms>5,5={r['t_av55']*1e3:.2f} AVfin={r['av']:.2f}",flush=True)
q=sys.argv[1]
if q=='act':
  for v in (4.8,5.2,5.6,6.4):
    f(f"ACTUAL FB abierta {v}",vbat=v,gap_ms=0,fallo='FB',fin=.16)
  for v in (4.8,5.6,6.4): f(f"ACTUAL U4 corto {v}",vbat=v,gap_ms=0,fallo='U4',fin=.16)
  f("ACTUAL FB+U4 5.6",vbat=5.6,gap_ms=0,fallo='FB+U4',fin=.16)
if q=='prop':
  for ov in ('PRE6','AVDD'):
   for v in (4.8,5.6,6.4):
    for fa in ('FB','U4','FB+U4'):
      f(f"PROP ov={ov} {fa} {v}",vbat=v,prop=True,ov=ov,fallo=fa,fin=.16)
if q=='arr':
  for vm,vp in ((.387,.396),(.3945,.400),(.400,.404)):
   for v in (4.6,4.7,4.8,4.9,5.6,6.4):
    f(f"PROP arranque VIT {vm}/{vp} {v}",vbat=v,prop=True,ov='AVDD',vitm=vm,vitp=vp,t_suelta=.06,fin=.1)
if q=='mant':
  for p in (False,True): f(f"START retenido con fallo doble FB+U4, prop={p}",vbat=5.6,prop=p,ov='AVDD' if p else 'PRE6',mantener=True,fallo='FB+U4',t_fallo=.03,fin=.25)
if q=='barr':
  for v in (4.8,5.2,5.6,6.0,6.4):
    for im in (.1,.3,1.,2.):
      for c in (20e-6,40e-6):
        for il in (10e-3,20e-3):
          r=sim(vbat=v,gap_ms=0,fallo='FB',imax=im,cpre=c,iload=il,fin=.14)
          if r['cortes']>1: print("ACTUAL FB reintenta",v,im,c,il,r['cortes'],"cortes en 40 ms",flush=True)
if q=='barrp':
  peor=0
  for v in (4.8,5.6,6.4):
    for im in (.1,.3,1.,2.):
      for c in (20e-6,40e-6):
        for ca in (15e-6,30e-6):
         for fa in ('U4','FB+U4'):
          r=sim(vbat=v,prop=True,ov='AVDD',fallo=fa,imax=im,cpre=c,cav=ca,vitp=.404,vitm=.400,fin=.14)
          peor=max(peor,r['avmax']); 
          if r['cortes']!=1 or r['en']: print("PROP mal",v,im,c,ca,fa,r['cortes'],r['en'])
          if r['avmax']>5.5: print("PROP >5,5",v,im,c,ca,fa,round(r['avmax'],2),round(r['t_av55']*1e3,2),'ms',flush=True)
  print('peor AVDD',peor)
if q=='vuelo':
  print("1. ACTUAL: soltar START. Vuelo del contacto (ms) maximo que mantiene el equipo encendido")
  for vm in (.387,.3945,.400):
    for v in (4.8,5.0,5.2,5.6,6.0,6.4):
      lo,hi=0.,5.
      for _ in range(9):
          m=(lo+hi)/2
          if sim(v,m,vitm=vm,fin=75e-3,t_suelta=40e-3)['en']: lo=m
          else: hi=m
      print(f"  VIT-={vm} VBAT={v}: {lo:.2f} ms")
