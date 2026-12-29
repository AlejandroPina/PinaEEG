import glob
for f in sorted(glob.glob("*.txt")):
    d=[list(map(float,l.split())) for l in open(f) if l.strip()]
    def cae(col,v): return next((r[0] for r in d if r[col]<v),None)
    print(f"{f:16s} VISO=0: PWR_EN {d[0][1]:.2f} AN_ON {d[0][3]:.2f} | PWR_EN<1,13 en {cae(1,1.13)} <0,97 en {cae(1,.97)} | AN_ON<1,0 en {cae(3,1.0)} <0,5 en {cae(3,.5)} | a 5 V: {d[-1][1]:.3f} {d[-1][3]:.3f}")
