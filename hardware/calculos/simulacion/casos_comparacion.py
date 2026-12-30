# Secuencia de ChatGPT 0.7: U6 (+2,5) habilitado con AN_EN; el inversor arranca cuando AVDD pasa de 0,6 V (U16); desacoplos a GND
import re,sys
from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import casos_simple as cs
def g(n,ilim=0.3,fuga=0,cruz=0.05,**k):
    f=cs.cir(n,clamp=False,ref=k.pop('ref',True),cap=cruz,**k); t=open(f,encoding='latin1').read()
    def r(a,b):
        nonlocal t; assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
    r("BE2 E2 0 V = (v(EP) > 1.2 ? 1 : 0)","BE2 E2 0 V = (v(ON) > 0.5 ? 1 : 0)*max(0,min(1,(v(VPI)-1.6)*10))")
    r("SIK VR1 IK SD 0 SWU","BCMP CM0 0 V = max(0,min(1,(v(AVDD)-0.55)*10))\nRCMP CM0 CMQ 1k\nCCMP CMQ 0 10n\nBSDL SD 0 I = (1-v(CMQ))*max(0,v(SD))*20m\nSIK VR1 IK SD 0 SWU")
    r("RSD VINV SD 1k","RSD VINV SD 10k")
    # permiso digital: Q3 desde AVDD, 10k/15k a EN de U7
    r("RBE VANA B2 100k","RBE AVDD B2 100k"); r("Q2 PE B2 VANA QP","Q2 PE B2 AVDD QP"); r("REB EP 0 27k","REB EP 0 15k")
    r("BE3 E3 0 V = v(ENP) > 0.8","BE3 E3 0 V = v(EP) > 0.8")
    # U14: limite de corriente entre VSYS y el interruptor
    r("BSW VSYS VANA I = max(0, min(5,",f"BSW VSYS VANA I = max(0, min({ilim},")
    # desacoplos de AVDD y AVSS a GND
    r("CPP AVDD CPX","CGA AVDD 0 3.3u\nCGS AVSS 0 3.3u\nCPP AVDD CPX")
    # consumo que el ADS1299 pasa de AVDD a AVSS: el modelo base ya lo incluye (BL)
    if fuga: r(".options","BLT AVDD AVSS I = %g*max(0,min(1,(v(AVDD)-0.7)*5))\n.options"%fuga)
    open(f,'w',encoding='latin1').write(t); return f
L=[g("g_372",vsys=3.72,fin=12e-3),g("g_372_peor",vsys=3.72,fin=12e-3,**cs.PEOR),g("g_372_i25",vsys=3.72,fin=12e-3,i=25e-3),g("g_372_i25_peor",vsys=3.72,fin=12e-3,i=25e-3,**cs.PEOR),
   g("g_372_cruz",vsys=3.72,fin=12e-3,cruz=3.0),g("g_372_sinref",vsys=3.72,fin=12e-3,ref=False),g("g_372_i200",vsys=3.72,fin=12e-3,ilim=0.2),
   g("g_apagar",vsys=3.72,ta=10e-3,ev="apagar",fin=25e-3),g("g_re1",vsys=3.72,en="15m 3.3 15.001m 0 16m 0 16.001m 3.3",fin=31e-3),g("g_re5",vsys=3.72,en="15m 3.3 15.001m 0 20m 0 20.001m 3.3",fin=35e-3),g("g_re15",vsys=3.72,en="15m 3.3 15.001m 0 30m 0 30.001m 3.3",fin=45e-3)]
# mi secuencia con el arbol de alimentacion de ChatGPT (3,72 V con limite de 200 y 300 mA) y desacoplos a GND
def m(n,ilim,cruz=0.05,**k):
    f=cs.cir(n,cap=cruz,**k); t=open(f,encoding='latin1').read()
    t=t.replace("BSW VSYS VANA I = max(0, min(5,",f"BSW VSYS VANA I = max(0, min({ilim},").replace("CPP AVDD CPX","CGA AVDD 0 3.3u\nCGS AVSS 0 3.3u\nCPP AVDD CPX")
    open(f,'w',encoding='latin1').write(t); return f
L+=[m("m_372_200",.2,vsys=3.72,fin=20e-3),m("m_372_300",.3,vsys=3.72,fin=20e-3),m("m_372_200_peor",.2,vsys=3.72,fin=20e-3,i=25e-3,**cs.PEOR),m("m_372_apagar",.2,vsys=3.72,ev="apagar",fin=45e-3),m("m_372_re5",.2,vsys=3.72,en="15m 3.3 15.001m 0 20m 0 20.001m 3.3",fin=35e-3)]
print(" ".join(L))
