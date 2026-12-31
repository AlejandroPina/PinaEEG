"""R176 o C77 en corto (VNEG_F a masa por r ohmios) con el firmware parado, v0.86. Circuito completo de casos_v086_analogica.py.
Ron = resistencia de cada uno de los 4 interruptores del modelo de U11; su resistencia de salida es aprox. 8*Ron + 1/(f*C) = 8*Ron + 1,6 ohm.
Uso: python casos_v086_corto.py ; python lanza.py 12 z_x_c_*.cir ; python analiza_v086_corto.py z_x_c_*.txt"""
from casos_v086_analogica import x
def c(n, ron=1.0, r=.02, **k):
    f = x("c_" + n, ev="inv_corto", falla="NIN 0", lim=.62, fin=45e-3, tref=11e-3, **k); t = open(f, encoding="latin1").read()
    def s(a, b):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    s(".model SW SW(Ron=1.0 ", f".model SW SW(Ron={ron} "); s(".model SWF SW(Ron=0.3 ", f".model SWF SW(Ron={r} ")
    a = "v(NIN) v(AVSS) v(AVDD) v(DVDD) v(VSYS) v(VPI) v(NEG) i(VRP) i(VB) v(VANA) v(ENP)"; assert t.count(a) == 2
    t = t.replace(a, "v(NIN) v(AVSS) v(AVDD) v(VSYS) v(VANA) v(VINV) v(NEG) v(NQ) v(CP) v(CM) v(PA) v(QA)"); open(f, "w", encoding="latin1").write(t); return f
if __name__ == "__main__":
    L = [c(f"ron{ron}_vto{v}_{T}C", ron=ron, vto=v, temp=T) for ron in (.6, 1.3, 2.9) for v, T in ((.65, 50), (1.45, 0))]
    L += [c(f"previo_ron{ron}", ron=ron, ta=1e-6) for ron in (.6, 1.3, 2.9)] + [c(f"ron1.3_r{r}", ron=1.3, r=r) for r in (10, 47, 100, 220)]
    print(" ".join(L))
