base="""bloqueo {n}
.model QN NPN(Is=6.7e-15 Bf={bf} Vaf=74 Rb=10 Rc=1 Cje=8p Cjc=4p Tf=300p Tr=250n Br=0.7)
VS SWON 0 4.2
R91 SWON PWR 100k
R14 PWR 0 1meg
VE ANEN 0 3.3
R96 ANEN ANON 1k
VI VISO 0 DC 0
R92 VISO B1 10k
R93 B1 0 10k
R94 VISO B2 10k
R95 B2 0 10k
{q4}
{q5}
.temp {t}
.control
dc VI 0 5 0.005
wrdata {n}.txt v(PWR) v(ANON)
.endc
.end
"""
Q4="Q4 PWR B1 0 QN"; Q5="Q5 ANON B2 0 QN"
c=[(f"t{t}",dict(t=t,bf=b,q4=Q4,q5=Q5)) for t,b in ((0,60),(25,150),(50,300))]
c+=[("q4_abierto",dict(t=25,bf=150,q4="",q5=Q5)),("q5_abierto",dict(t=25,bf=150,q4=Q4,q5="")),("q4_corto",dict(t=25,bf=150,q4="RC4 PWR 0 1",q5=Q5)),("q5_corto",dict(t=25,bf=150,q4=Q4,q5="RC5 ANON 0 1"))]
for n,k in c: open(n+".cir","w").write(base.format(n=n,**k))
print(" ".join(n+".cir" for n,_ in c))
