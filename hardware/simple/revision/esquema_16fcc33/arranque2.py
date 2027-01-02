"""PinaEEG Simple. Arranque y corte propuestos: modelo de comportamiento vectorizado. Python 3 y numpy.
Red: R5 VBAT-UV, R6 UV-masa, RF fija RUN-UV, START SPDT. NO carga CS por RS. NC descarga CS por RD,
OUTB a UV, OUTA a RUN, EN de U4 a RUN. PRE = 0,8(1+R10/R11). OUTB vigila PRE.
Hipótesis: salidas de 50 ohm, retardos típicos 18/29 us, U3 1 A hasta PG y luego IMAX, U2 1 A al cargar 3V3.
No son modelos del fabricante. Los tiempos y picos son orientativos."""
import numpy as np
def simula(n, fin, vemf=5.6, rbat=.35, r5=178e3, r6=10e3, rf=259e3, rs=240e3, rd=249e3, cs=470e-9, c1=150e-9, r1=10e3,
           vitp=.400, vitm=.3945, ibias=0., r7=130e3, r8=10e3, vpre=5.32, cpre=40e-6, cav=30e-6, iav=15e-3, idig=.12,
           imax=2., ovp=12., fb=0, u4=0, vv=0, t_fallo=0., boton=lambda t:0, radio=lambda t:0, bat=lambda t:1,
           vcs0=0., ciego=1, enc0=0, dt=2e-6, traza=None):
    a=lambda x:np.broadcast_to(np.asarray(x,float),(n,)).copy()
    vemf,rbat,r5,r6,rf,rs,rd,cs,c1,r1,vitp,vitm,ibias,r7,r8,vpre,cpre,cav,iav,idig,imax,ovp,fb,u4,vv,t_fallo,vcs=map(a,
      (vemf,rbat,r5,r6,rf,rs,rd,cs,c1,r1,vitp,vitm,ibias,r7,r8,vpre,cpre,cav,iav,idig,imax,ovp,fb,u4,vv,t_fallo,vcs0))
    cb=40e-6; c3=80e-6; z=np.zeros(n); vb=vemf.copy(); run=z.copy(); pre=z.copy(); av=z.copy(); v3=z.copy()
    uv=vb/r5/(1/r5+1/r6+1/rf); A=np.ones(n,bool); B=~A; en=~A; pg=~A; u4on=~A; ta=z.copy(); tb=z.copy(); tvd=z+1.
    arr=z.copy(); cor=z.copy(); pmax=z.copy(); amax=z.copy(); t55=z.copy(); rmin=z+9; t3=z.copy()
    if enc0: A[:]=False; en[:]=True; pg[:]=True; u4on[:]=True; pre=vpre.copy(); av=z+5.; v3=z+3.3; uv=vb*(1/r5+1/rf)/(1/r5+1/r6+1/rf)
    for i in range(int(round(fin/dt))):
        t=i*dt; f=t>=t_fallo; Fb=(fb>0)&f; U4=(u4>0)&f; Vv=(vv>0)&f
        # supervisor segun VDD: <0,8 V indefinido (abierto); <1,5 V OUTA baja y OUTB abierta; 450 us tras 1,8 V: abierto si ciego
        tvd=np.where(vb>1.8,tvd+dt,0.); vivo=vb>1.5; ar=(vb>1.8)&(tvd<450e-6)
        Ac=np.where(vb<.8,False,np.where(~vivo,True,np.where(ar,not ciego,A))); Bc=B&vivo&~ar
        g=1/r1+1/rf+Ac/50.; run=(vb/r1+uv/rf)/g
        p=np.asarray(boton(t),float)*np.ones(n); ip=(p>=1)*(vb-vcs-uv)/rs
        vcs+=(ip-((p==0)|(p==2))*vcs/rd)/cs*dt
        uv+=((vb-uv)/r5-uv/r6+(run-uv)/rf+ip-Bc*uv/50.-ibias)/c1*dt
        cond=np.where(A,uv>vitp,uv<vitm); ta=np.where(cond&vivo&~ar,ta+dt,0); s=ta>np.where(A,29e-6,18e-6); A=np.where(~vivo,True,A^s); ta=np.where(s,0,ta)
        ov=pre*r8/(r7+r8); cond=np.where(B,ov<vitm,ov>vitp); tb=np.where(cond,tb+dt,0); s=tb>np.where(B,29e-6,18e-6); B=B^s; tb=np.where(s,0,tb)
        e=np.where(en,run>.7,run>.8)&(vb>2.7); arr+=e&~en; cor+=en&~e; en=e
        u4on=np.where(u4on,run>.4,run>.9)
        pg=en&(pg|(pre>.95*vpre)); lim=np.where(pg,imax,1.)
        i3=np.where(en,np.where(Fb,np.where(pre<ovp,lim,0.),np.clip((vpre-pre)*5+iav,0,lim)),0.)
        ivv=Vv*(vb-pre)/.3
        rr=np.where(U4,4.9,5.7); i4=np.where(U4,(pre-av)/rr,np.where(u4on&(av<5),np.clip((pre-av)/rr,0,.4),0.))
        pre+=(i3+ivv-i4-pre/8e4)/cpre*dt; av=np.maximum(av+(i4-(av>2)*iav-av/4.7e3)/cav*dt,0)
        i2=np.where(en,np.where(v3<3.25,1.,idig+np.asarray(radio(t))),0.)
        v3=np.clip(v3+(i2-(v3>2.4)*(idig+np.asarray(radio(t))))/c3*dt,0,3.3)
        il=np.where(en,(v3*i2/.85+pre*i3/.8)/np.maximum(vb,2.),0.)+ivv
        vb=np.maximum(vb+(bat(t)*(vemf-vb)/rbat-il-vb/9e3)/cb*dt,0)
        pmax=np.maximum(pmax,pre); amax=np.maximum(amax,av); t55+=(av>5.5)*dt
        if traza is not None and i%50==0: traza.append((t,vb[0],uv[0],run[0],pre[0],av[0],v3[0]))
    return dict(en=en,arr=arr,cortes=cor,pmax=pmax,amax=amax,t55=t55*1e3,av=av,pre=pre,v3=v3,uv=uv)

# Adaptación de revision-simple 8bbd56d, hardware/simple/revision/corte_propuesto.py.
# 1 = NO, 0 = NC, -1 = entre contactos. La realimentación RF es fija.
if __name__ == "__main__":
    from itertools import product
    pilas = [4.9, 5.1, 5.6, 6.4]
    casos = list(product(pilas, [.15,.55], [.8,1.2], [-325e-9,325e-9],
                         [False,True], [120e-9,180e-9], [False,True], [False,True]))
    v,r,k,i,rebote,cuv,reintento,retenido = np.array(casos).T
    def contacto(t):
        if t < .003:
            return 0
        if t < .0032:
            return -1
        if t < .025:
            abierto = (.0035<t<.004 or .005<t<.006)
            return np.where(rebote.astype(bool) & abierto,-1,1)
        return np.where(retenido,1,-1 if t<.0252 else 0)

    rd_max = 249000*1.001
    residual = 6.4*np.exp(-1/(rd_max*470e-9*1.2))
    x = simula(len(v),.042,vemf=v,rbat=r,rd=rd_max,cs=k*470e-9,
               vcs0=reintento*residual,ibias=i,vitp=.404,vitm=.400,
               r5=178178,r6=9990,rs=240240,rf=259259,c1=cuv,boton=contacto,
               radio=lambda t:.4*(.030<t<.032))
    for retry,held,volts in product([0,1],[0,1],pilas):
        sel=(reintento==retry)&(retenido==held)&(v==volts)
        ok=x['en'] & (x['arr']==1) & (x['cortes']==0)
        print("Reintento",retry,"retenido",held,volts,"V",sum(ok[sel]),"/",sum(sel))
