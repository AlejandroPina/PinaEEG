"""Arranque y corte de U1-U4. Modelo de comportamiento, Python 3 sin dependencias. dt = 1 us."""
R1,R2,R3,R4,R5,R6=10e3,10e3,20e3,249e3,178e3,10e3
C1=100e-9
def sim(vbat, gap_ms=5., rebote=False, t_suelta=60e-3, fin=120e-3, fallo=None, t_fallo=100e-3, prop=False,
        ov='PRE6', vitm=.3945, vitp=.400, cpre=40e-6, cav=30e-6, iload=15e-3, imax=2., ovp=12., mantener=False, dt=1e-6):
    if ov=='PRE6': kov=1/16.
    else: kov=1/13.4
    uv=vbat*.0513; run=0.; pre=0.; av=0.; vcs=0.
    A=True; B=False       # A: OUTA conduce; B: OUTB conduce
    ta=tb=0.; en=False; pg=False
    n=int(fin/dt); t_on=10e-3; r=dict(cortes=0,arr=0,pmax=0,avmax=0,t_av55=0.,ton=0.,vis=[])
    for i in range(n):
        t=i*dt
        # mando: posición del contacto
        if mantener: puls = t>=t_on
        else: puls = t_on<=t<t_suelta
        if not prop:
            pos='NO' if puls else 'NC'
            if t_suelta<=t<t_suelta+gap_ms*1e-3 and not mantener: pos=None
            if t_on<=t<t_on+gap_ms*1e-3: pos=None
            if rebote and t_suelta-1e-3<=t<t_suelta and int(t/.2e-3)%2: pos=None
        # nodo RUN y corriente hacia UV
        g=1/R1; j=vbat/R1
        if A: g+=1/50.
        if B and not prop: g+=1/50.
        iuv=(vbat-uv)/R5-uv/R6
        if prop:
            g+=1/259e3; j+=uv/259e3; run=j/g; iuv+=(run-uv)/259e3
            if puls:
                ib=(vbat-vcs-uv)/249e3; vcs+=(ib-vcs/2.2e6)/1e-6*dt; iuv+=ib
            else: vcs-=vcs/2.2e6/1e-6*dt
            if B: iuv-=uv/50.
        else:
            if pos=='NC': g+=1/(R2+R4); j+=uv/(R2+R4)
            run=j/g
            if pos=='NC': iuv+=(run-uv)/(R2+R4)
            if pos=='NO': iuv+=(vbat-uv)/(R3+R4)
        uv+=iuv/C1*dt
        # comparador A: OUTA baja si uv<VIT- (18 us), se libera si uv>VIT+ (29 us)
        if not A and uv<vitm: ta+=dt
        elif A and uv>vitp: ta+=dt
        else: ta=0
        if ta>(18e-6 if not A else 29e-6): A=not A; ta=0
        s=(pre if ov=='PRE6' else av)*kov
        if not B and s>vitp: tb+=dt
        elif B and s<vitm: tb+=dt
        else: tb=0
        if tb>(18e-6 if not B else 29e-6): B=not B; tb=0
        e=run>(.7 if en else .8)
        if e and not en: r['arr']+=1; r['vis'].append(('on',round(t*1e3,2)))
        if en and not e: r['cortes']+=1; r['vis'].append(('off',round(t*1e3,2)))
        en=e
        f = fallo if t>=t_fallo else None
        # U3
        i3=0.
        if en:
            if pre>.95*6: pg=True
            lim=imax if pg else 1.
            if f in('FB','FB+U4'): i3=lim if pre<ovp else 0.
            else: i3=min(lim,max(-.5,(6-pre)*5+iload))
        else: pg=False
        # R13 + U4
        rs=4.7+(.2 if f in('U4','FB+U4') else 1.0)
        if f in('U4','FB+U4'): i4=(pre-av)/rs
        else: i4=min(.4,max(0,(pre-av)/rs)) if av<5 else 0.
        pre+=(i3-i4-pre/77e3)/cpre*dt
        av+=(i4-(iload if av>2 else 0)-av/4.7e3)/cav*dt; av=max(av,0)
        r['pmax']=max(r['pmax'],pre); r['avmax']=max(r['avmax'],av)
        if av>5.5: r['t_av55']+=dt
        if en: r['ton']+=dt
    r.update(en=en,pre=pre,av=av,uv=uv); return r
