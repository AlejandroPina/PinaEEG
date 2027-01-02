"""Ruido termico de las cadenas de entrada con el filtro sinc3 del ADS1299 y corrientes en averia. Python 3 y numpy.
Cadena: Ra (electrodo) - Rb - nodo ESD - Rc - chip. Opcion: C en paralelo con Rb y con Rc.
Ruido ADS: tabla 4 de la ficha, ganancia 24 (0,14 uV en 250 SPS, 0,20 en 500, 0,28 en 1000), tratado como blanco.
OPA387: 8,5 nV/rHz y 70 fA/rHz x R. Sin ruido de reloj, electrodos, 50 Hz ni fugas."""
import numpy as np
kT4=4*1.380649e-23*298.15; f=np.arange(.05,6000,.1)   # Hz, paso 0,1
def sinc3(f,fs):
    M=256; fm=fs*M; x=np.sin(np.pi*f*M/fm)/(M*np.sin(np.pi*f/fm)); return np.abs(x)**3
def psd(c,C): # V^2/Hz de una cadena (ra,rb,rc)
    w=2*np.pi*f; z=c[0]+sum(r/(1+1j*w*r*C) for r in c[1:]); return kT4*z.real, abs(z)
def rms(S,fs,a=1,b=70): # plegado por muestreo, banda a-b
    y=S*sinc3(f,fs)**2; t=0.
    g=np.abs((f+fs/2)%fs-fs/2); return np.sqrt((y*((g>=a)&(g<=b))).sum()*.1)*1e6
ads={250:.14,500:.20,1000:.28}
def canal(c,C=0,fs=250,tipo='comun',a=1,b=70,nref=1):
    s,z=psd(c,C); enb=(sinc3(f,fs)**2).sum()*.1; A=(ads[fs]*1e-6)**2/enb*np.ones_like(f)
    if tipo=='comun': t=s+s/nref; x=(8.5e-9)**2+(70e-15*z/nref)**2
    else: t=2*s; x=0
    return rms(t,fs,a,b),rms(t+A+x,fs,a,b)
V={'3x68k (actual)':((68e3,)*3,0),'3x47k':((47e3,)*3,0),'3x40,2k':((40.2e3,)*3,0),'3x30k':((30e3,)*3,0),
   '3x68k, C 47 nF':((68e3,)*3,47e-9),'3x68k, C 100 nF':((68e3,)*3,100e-9),'3x68k, C 220 nF':((68e3,)*3,220e-9)}
def corr(c,v):
    a,b,d=(x*.999 for x in c); R=a+b+d
    return [v/(2*R), v/(R+R/12), v/(R-max(b,d)+R/12), v/(a+b+R/12), v/(a+b)]
if __name__=="__main__":
    print("ENBW sinc3:",{fs:round(float((sinc3(f,fs)**2).sum()*.1),1) for fs in ads})
    print("\nuV RMS, 1-70 Hz, 250 SPS. Columnas: solo resistencias / total")
    for n,(c,C) in V.items():
        q=[canal(c,C,250,t,nref=r) for t,r in(('bipolar',1),('comun',1),('comun',2))]
        print(f"{n:18} bipolar {q[0][0]:.3f}/{q[0][1]:.3f}  comun {q[1][0]:.3f}/{q[1][1]:.3f}  comun con 2 electrodos REF {q[2][0]:.3f}/{q[2][1]:.3f}")
    print("\nTotal canal comun por tasa, banda 1-70:",{n:[round(canal(c,C,fs)[1],3) for fs in ads] for n,(c,C) in V.items() if n[:2]=='3x'})
    print("\nTotal canal comun 250 SPS por banda (4-8, 8-12, 12-15, 20-30, 35-45, sin filtrar 0-125)")
    for n,(c,C) in V.items(): print(f"{n:18}",[round(canal(c,C,250,a=a,b=b)[1],3) for a,b in((4,8),(8,12),(12,15),(20,30),(35,45),(0,125))])
    print("\nuA en continua por un electrodo. A: una entrada a V, BIAS a masa. B: chip averiado, un electrodo a V y 12 a masa.")
    print("C: B mas un tramo (o su C) en corto. D: protector ESD a masa y 12 cadenas a V. E: D con retorno ideal")
    for n in('3x68k (actual)','3x47k','3x40,2k','3x30k'):
        for v in(5.25,5.4,6.4): print(f"{n:16}{v:5} V ",' '.join(f"{k} {i*1e6:5.1f}" for k,i in zip('ABCDE',corr(V[n][0],v))))
    print("\nEscalon con C: pico (C en corto instantaneo, caso B):",{v:round(v/(68e3*.999*13/12)*1e6,1) for v in(5.25,6.4)},"uA")
    for C in(47e-9,100e-9,220e-9):
        _,z=psd((68e3,)*3,C);z1=abs(68e3+2*68e3/(1+2j*np.pi*31.2*68e3*C*1.1));z2=abs(68e3+2*68e3/(1+2j*np.pi*31.2*68e3*C*.9))
        print(f"C {C*1e9:.0f} nF: tau {68*C*1e6:.1f} ms; |Z| a 31,2 Hz con C +-10%: {z1/1e3:.1f}-{z2/1e3:.1f} kohm")
