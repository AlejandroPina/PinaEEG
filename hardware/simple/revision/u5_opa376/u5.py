"""Revision de U5 = OPA376AIDBVR: ruido, rechazo, BIAS, estabilidad con carga y reparto de corrientes. Python 3 y numpy.
Uso: python u5.py ruido|rechazo|bias|estabilidad|corrientes
Ruido de tension leido de la figura 5 (SBOS406G): 54 nV/rHz a 1 Hz, 18,5 a 10, 9 a 100, 7,4 a 1 kHz -> e^2 = 54^2/f + 7,4^2."""
import sys, os
import numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
R=203796.; kT4=4*1.380649e-23*298.15
def ruido():
    f=np.arange(.05,6000,.1); ads={250:.14,500:.20,1000:.28}
    def rms(E,fs,a=1,b=70):
        g=np.abs((f+fs/2)%fs-fs/2); return np.sqrt((E*((g>=a)&(g<=b))).sum()*.1)*1e6
    for fs in ads:
        M=1024000/fs; H=np.abs(np.sin(np.pi*f/fs)/(M*np.sin(np.pi*f/1.024e6)))**6
        enb=H.sum()*.1; A=(ads[fs]*1e-6)**2/enb; t=2*kT4*204e3
        e6=(54e-9)**2/f+(7.4e-9)**2+(2e-15*204e3)**2; e7=(8.5e-9)**2+(70e-15*204e3)**2
        print(f"{fs} SPS 1-70 Hz uV RMS: bipolar {rms((t+A)*H,fs):.3f}  OPA387 {rms((t+A+e7)*H,fs):.3f}  OPA376 {rms((t+A+e6)*H,fs):.3f}  solo OPA376 {rms(e6*H,fs):.3f}  0,5-70: {rms((t+A+e6)*H,fs,.5):.3f}")
        if fs==250: print("   por banda OPA387/OPA376:",{b:(round(float(rms((t+A+e7)*H,fs,*b)),3),round(float(rms((t+A+e6)*H,fs,*b)),3)) for b in((1,4),(4,8),(8,12),(12,15),(20,30))})
def _e():
    import entradas_bias as e; return e
def rechazo():
    e=_e(); q=lambda x:[round(float(np.percentile(x,p)),1) for p in(0,5,50)]
    print("Rechazo de modo comun a 50 Hz antes de BIAS, dB. 300 sorteos, contactos 5-50k. min/p5/p50, canales con referencia comun")
    for modo in('8','5+3'):
        for n,c in(('OPA387 3 pF',3),('OPA376 13 pF',13),('OPA376 + C50 15 pF',28)):
            rng=np.random.default_rng(7); x=[]
            for _ in range(300):
                k=dict(rc=rng.uniform(5e3,50e3,12),cab=rng.uniform(60e-12,140e-12,12),cpar=rng.uniform(2e-12,8e-12,(12,3)),crefp=c*1e-12*rng.uniform(.8,1.2))
                x+=list(-e.db(e.conv(50,modo,**k))[3 if modo=='5+3' else 0:])
            print(f"  {modo:4}{n:20}",q(x))
def bias():
    e=_e(); print("Lazo BIAS, 33 nF, mascara CH5-8, 60 sorteos: margen minimo (grados) y reduccion a 50 Hz (dB)")
    for modo in('8','5+3'):
        for c in(3,13,28):
            rng=np.random.default_rng(3); pm=[];rd=[]
            for _ in range(60):
                k=dict(rc=rng.uniform(5e3,50e3,12),cab=rng.uniform(60e-12,300e-12,12),cpar=rng.uniform(2e-12,8e-12,(12,3)),rcb=rng.uniform(5e3,50e3),cabb=rng.uniform(60e-12,300e-12),body=rng.uniform(100e-12,500e-12),crefp=c*1e-12)
                pm.append(e.margen(modo,(4,5,6,7),**k)[0]); rd.append(e.db(1+e.lazo(50,modo,(4,5,6,7),**k)))
            print(f"  {modo:4}{c:3} pF  margen {min(pm):.1f}  reduccion {min(rd):.1f}..{max(rd):.1f}")
f=np.logspace(3,8.5,6000); s=2j*np.pi*f
def zo(t): return 170.+0*s if t=='fija' else 170*s/(s+2*np.pi*4e5)+2     # figura 21, curva de 400 uA
def lazo(cl,rs,t,gbw,p2,ent=True,k=1.):
    zl=rs+1/(s*cl); zl=1/(1/zl+s*(13e-12+10e-12)+1/1e4)      # -IN y pistas antes de Rs
    Z=zo(t)*k; A=2*np.pi*gbw/s/(1+s/(2*np.pi*p2)); b=zl/(zl+Z)
    if ent:  # realimentacion positiva por la capacidad diferencial 6,5 pF hacia +IN (13 pF y 68k)
        y=s*6.5e-12; b=b*(1-y/(y+s*13e-12+1/68e3))
    return A*b
def medidas(L):
    m=abs(L); i=np.where((m[:-1]>1)&(m[1:]<=1))[0]; ph=np.degrees(np.unwrap(np.angle(L)))
    return min(180+ph[j] for j in i), 20*np.log10(max(abs(L/(1+L))))
def sobre(L):  # sobreimpulso al escalon por integral de Re(H)
    H=(L/(1+L)).real; t=np.linspace(2e-8,6e-6,500); w=2*np.pi*f
    y=np.array([np.trapezoid(2/np.pi*H*np.sin(w*x)/w,w)+2/np.pi*w[0]*x for x in t]); return (max(y)-1)*100
def estabilidad():
    print("Ajuste del segundo polo con la figura 16 (sin Rs): sobreimpulso % leido 100 pF 22, 200 pF 34, 500 pF 50")
    P={}
    for t in('fija','fig21'):
        best=None
        for p2 in np.array([3,4,5,6,8,10,12,15,20,30,50])*1e6:
            o=[float(sobre(lazo(c,1e-3,t,5.5e6,p2,False))) for c in(100e-12,200e-12,500e-12)]; er=sum((a-b)**2 for a,b in zip(o,(22,34,50)))
            if best is None or er<best[0]: best=(er,p2,o)
        P[t]=best[1]; print(' ',t,'p2',best[1]/1e6,'MHz',[round(x,1) for x in best[2]])
    print("Margen de fase / pico dB. CL = carga total en REF_LOCAL. Peor de GBW x0,7-1,3, Zo x0,6-1,5")
    for rs in(1e-3,22*.99,47,100,220):
        for t in P:
            r=[]
            for cl in(150e-12,300e-12,600e-12,1e-9,2e-9,5e-9):
                m=[medidas(lazo(cl,rs,t,g*5.5e6,P[t],True,k)) for g in(.7,1,1.3) for k in(.6,1,1.5)]
                r.append(f"{min(x[0] for x in m):.0f}/{max(x[1] for x in m):.1f}")
            print(f"  R54 {rs:5.0f} Zo {t:6}",dict(zip(('150p','300p','600p','1n','2n','5n'),r)))
def corrientes():
    print("13 cadenas (8 CH, 3 AUX, REF, BIAS). k a V y el resto a masa, cuerpo equipotencial. uA total / por contacto del lado pequeno")
    for n in(12,13):
        for v in(5.25,6.4):
            q=[(v/(R/k+R/(n-k))*1e6,k) for k in range(1,n)]; t,k=max(q); print(f"  {n} cadenas {v} V: maximo {t:.1f} con {k}/{n-k}, {t/min(k,n-k):.1f} por contacto; 1/{n-1}: {q[0][0]:.1f}")
    print("Retorno ideal: 3 tramos 6,4 V %.1f; 2 tramos %.1f; 1 tramo %.1f; 3 tramos 12 V %.1f"%tuple(x*1e6 for x in(6.4/R,6.4/(R*2/3),6.4/(R/3),12/R)))
if __name__=='__main__': globals()[sys.argv[1]]()
