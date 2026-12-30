"""Enclavado de U18 con las cargas de la v0.84. Sobre casos_v083_corte.py: sin la rama de U7 (RI3, CI3, BI3), sin el doble consumo de VPOS_IN (BI2) y con R175, 5 uF y 5 mA digitales tras U6.
Uso: python casos_v084_corte.py ; python lanza.py 8 *.cir ; python analiza_v083_corte.py *.txt"""
import re
import casos_v083_corte as c3
orig = c3.c

def c(n, *a, dig=5, **k):
    f = orig(n, *a, **k); t = open(f, encoding="latin1").read()
    t, m = re.subn(r"^(RI3|CI3|BI3|BI2) .*\n", "", t, flags=re.M); assert m == 4, m
    assert t.count("RAV AVDD 0 2.2k") == 1
    t = t.replace("RAV AVDD 0 2.2k", f"RAV AVDD 0 2.2k\nR175 AVDD DVDD 10\nCDVX DVDD 0 5u\nBDVX DVDD 0 I = {dig}m*min(1,max(0,v(DVDD)))\nVU7X U7_IN 0 0")
    open(f, "w", encoding="latin1").write(t); return f

if __name__ == "__main__":
    c3.c = c; s = open(c3.__file__, encoding="utf8").read(); s = s[s.index('if __name__'):].replace("    print(", "    0 and print(")
    e = {**c3.__dict__, "__name__": "__main__"}; exec(s, e)
    L = e["L"]; OFF = "PWL(0 0 10u 5 25m 5 25.01m 0 {} 0 {} 5)"
    L += [c("R_pilas_fuera_20ms", vb=OFF.format("45m", "45.01m")), c("R_sw4_otra_vez", "v(FA)", btn="0 0 5m 0 5.001m 1 8m 1 8.001m 0 40m 0 40.001m 1 43m 1 43.001m 0"), c("R_dig10", "v(FA)", dig=10), c("R_dig0", "v(FA)", dig=0)]
    print(" ".join(L))
