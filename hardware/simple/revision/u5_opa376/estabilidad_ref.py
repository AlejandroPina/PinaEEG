"""Repite el margen de u5.py con la impedancia completa de REF vista por IN+: contacto, cable, 3x68k, protector y parasitos."""
import numpy as np, itertools
import u5
s=u5.s; P={'fija':20e6,'fig21':30e6}
def zref(rc,cab,cp,abierto=False):
    p=lambda z,c:1/(1/z+s*c)
    z=p(1e9 if abierto else rc,cab)
    for c in (cp,cp+.5e-12): z=p(z+68e3,c)     # nodo intermedio y nodo ESD
    return z+68e3                              # hasta REF_IN; su capacidad se suma abajo
def L(cl,rs,t,g,k,z,cin,cd=6.5e-12):
    zl=rs+1/(s*cl); zl=1/(1/zl+s*23e-12+1e-4); Z=u5.zo(t)*k
    y=s*cd; b=zl/(zl+Z)*(1-y/(y+s*cin+1/z))
    return 2*np.pi*g/s/(1+s/(2*np.pi*P[t]))*b
if __name__=='__main__':
    zs=[zref(rc,cab,cp) for rc in(0.1,5e3,50e3) for cab in(60e-12,300e-12) for cp in(1e-12,8e-12)]+[zref(0,100e-12,c,True) for c in(1e-12,8e-12)]
    for rs in(22,100,220):
        r=[]
        for cl in(100e-12,300e-12,600e-12,1e-9):
            m=[u5.medidas(L(cl,rs,t,g*5.5e6,k,z,ci)) for t in P for g in(.7,1,1.3) for k in(.6,1,1.5) for z in zs for ci in(10e-12,13e-12,21e-12)]
            r.append((f"{cl*1e12:.0f} pF",f"{min(x[0] for x in m):.1f} grados, pico {max(x[1] for x in m):.1f} dB"))
        print("R54",rs,dict(r),flush=True)
