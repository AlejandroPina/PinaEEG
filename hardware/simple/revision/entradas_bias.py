"""Red completa de entradas: matriz de nodos con los 13 electrodos, parásitos y BIAS. numpy."""
import numpy as np
K=1.380649e-23; T=298.15; rng=np.random.default_rng(1)
def red(f, modo, rc, cab, cpar, activos=None, crefp=3e-12, body=150e-12, rcb=10e3, cabb=100e-12, cin=20e-12, cd=47e-12):
    """modo '8' u '5+3'. rc, cab: 12 valores (CH1-8, AUX1-3, REF). cpar 12x3. Devuelve tensiones por 1 V en cuerpo o por 1 V en BIASOUT."""
    s=2j*np.pi*f; N=1+12*4+1+3; Y=np.zeros((N,N),complex)
    def g(a,b,y):
        if a is not None: Y[a,a]+=y
        if b is not None: Y[b,b]+=y
        if a is not None and b is not None: Y[a,b]-=y; Y[b,a]-=y
    nd=lambda e,k:1+4*e+k       # k=0 cable, 1,2,3 nodos tras cada 68k
    for e in range(12):
        g(0,nd(e,0),1/rc[e]); g(nd(e,0),None,s*cab[e])
        for k in range(3): g(nd(e,k),nd(e,k+1),1/68e3); g(nd(e,k+1),None,s*cpar[e,k])
    ref=49                       # REF_LOCAL, fuente ideal = nodo REF_IN
    g(nd(11,3),None,s*crefp)
    P=[]
    for c in range(8):
        g(nd(c,3),None,s*cin)
        if modo=='5+3' and c<3: p=nd(8+c,3)
        else: p=ref
        g(p,None,s*cin); g(nd(c,3),p,s*cd); P.append(p)
    if modo=='8':
        for a in range(3): pass
    b0=50                        # BIAS: BIASOUT -204k- cable -contacto- cuerpo
    g(b0,0,1/rcb); g(b0,None,s*cabb)
    g(0,None,s*body)
    return Y,nd,P,ref,b0
def resuelve(Y,nd,ref,b0,fuente,N=53):
    """fuente: ('cuerpo') impone 1 V en cuerpo; ('bias') 1 V en BIASOUT a través de 204k"""
    A=Y.copy(); I=np.zeros(N,complex)
    A[ref,:]=0; A[ref,ref]=1; A[ref,nd(11,3)]=-1
    for k in (51,52): A[k,k]=1
    A[b0,b0]+=1/204e3
    if fuente=='bias': I[b0]=1/204e3
    else: A[0,:]=0; A[0,0]=1; I[0]=1
    return np.linalg.solve(A,I)
def lazo(f,modo,masc,cf=33e-9,rf=1e6,gbw=100e3,**k):
    Y,nd,P,ref,b0=red(f,modo,**k); v=resuelve(Y,nd,ref,b0,'bias'); s=2j*np.pi*f
    zf=rf/(1+s*rf*cf); S=sum(v[nd(c,3)]+v[P[c]] for c in masc); A=2*np.pi*gbw/s
    return S*zf/220e3/(1+(1+2*len(masc)*zf/220e3)/A)
def conv(f,modo,**k):
    Y,nd,P,ref,b0=red(f,modo,**k); v=resuelve(Y,nd,ref,b0,'cuerpo')
    return np.array([v[P[c]]-v[nd(c,3)] for c in range(8)])
def margen(modo,masc,**k):
    fs=np.logspace(0,5,400); L=np.array([lazo(f,modo,masc,**k) for f in fs]); m=abs(L); x=np.where((m[:-1]>1)&(m[1:]<=1))[0]
    if len(x)==0: return None,None
    pm=[180+np.degrees(np.unwrap(np.angle(L))[i]) for i in x]; return min(pm),fs[x[-1]]
db=lambda x:20*np.log10(abs(x))
nom=dict(rc=np.full(12,10e3),cab=np.full(12,100e-12),cpar=np.full((12,3),0.))
if __name__=='__main__':
    print('comprobacion con referencia.py (10k,100pF seguidor: 58,8 dB; lazo 33 nF)')
    print(' conv',db(conv(50,'8',**nom)).round(1)[:1],' reduccion 50 Hz',round(db(1+lazo(50,'8',(4,5,6,7),**nom)),1),' margen',margen('8',(4,5,6,7),**nom))
    print('Contactos 5-50k, cables 60-140 pF, parasitos 2-8 pF por nodo, 300 sorteos')
    for modo in('8','5+3'):
      for cr in(3e-12,18e-12):
        com=[];bip=[]
        for _ in range(300):
            k=dict(rc=rng.uniform(5e3,50e3,12),cab=rng.uniform(60e-12,140e-12,12),cpar=rng.uniform(2e-12,8e-12,(12,3)),crefp=cr)
            d=-db(conv(50,modo,**k)); com+=list(d[3:]);bip+=list(d[:3])
        q=lambda x:[round(float(np.percentile(x,p)),1) for p in(5,50)]
        print(' ',modo,'C50=0' if cr<4e-12 else 'C50=15p','comunes p5/p50',q(com),'bipolares' if modo=='5+3' else 'CH1-3',q(bip))
    print('BIAS: margen minimo y reduccion minima a 50 Hz, 60 sorteos por fila; masc. CH5-8')
    for modo in('8','5+3'):
      for cf in(10e-9,22e-9,33e-9,47e-9):
        pm=[];rd=[]
        for _ in range(60):
            k=dict(rc=rng.uniform(5e3,50e3,12),cab=rng.uniform(60e-12,300e-12,12),cpar=rng.uniform(2e-12,8e-12,(12,3)),rcb=rng.uniform(5e3,50e3),cabb=rng.uniform(60e-12,300e-12),body=rng.uniform(100e-12,500e-12),cf=cf)
            pm.append(margen(modo,(4,5,6,7),**k)[0]); rd.append(db(1+lazo(50,modo,(4,5,6,7),**k)))
        print(' ',modo,f'{cf*1e9:.0f} nF margen {min(pm):.1f} reduccion {min(rd):.1f}..{max(rd):.1f} dB')
    print('BIAS con electrodos sueltos (contacto 100M), 33 nF')
    for t,off in(('ninguno',[]),('CH5',[4]),('CH5-7',[4,5,6]),('REF',[11]),('REF y CH5',[11,4])):
        k=dict(rc=nom['rc'].copy(),cab=nom['cab'],cpar=np.full((12,3),5e-12)); k['rc'][off]=1e8
        print('  suelto',t,'margen',margen('8',(4,5,6,7),**k),'reduccion',round(db(1+lazo(50,'8',(4,5,6,7),**k)),1))
    for ctot in (150e-12,1e-9,3e-9):
        k=dict(nom); k['cabb']=ctot; print('  cable BIAS apantallado',ctot,margen('8',(4,5,6,7),**k))
    # ruido
    B=69; r=lambda R:np.sqrt(4*K*T*R*B)*1e6; ads=.14; i_op=70e-15*204e3*np.sqrt(B)*1e6; e_op=8.5e-9*np.sqrt(B)*1e6
    for R in(204e3,186e3,150e3,100e3):
        t=np.sqrt(2*r(R)**2+ads**2+e_op**2+i_op**2); print(f'ruido R={R/1e3:.0f}k: resist. {np.sqrt(2)*r(R):.3f}  total con ADS 0,14 y OPA387 {t:.3f}; contactos 10k: {np.sqrt(t*t+2*r(10e3)**2):.3f}')
