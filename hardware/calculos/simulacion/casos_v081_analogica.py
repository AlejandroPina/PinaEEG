"""Secuencia analogica con los cambios de la v0.81: U7 filtrado (R124 4,7 ohm + 10 uF), D9 a su entrada y descarga de VPWR por U17 (300 ohm) al cortar.
Parte de casos_v08.py; se analiza con analiza_v08.py. Los nombres llevan z_ delante."""
import casos_v08 as c8

def z(n, vpwr_dreno=False, **k):
    f = c8.u("z_" + n, **k); t = open(f, encoding="latin1").read()
    def r(a, b, m=1):
        nonlocal t; assert t.count(a) == m, (a, t.count(a)); t = t.replace(a, b)
    r("min((3.0*v(EN3)-v(DVDD))*5, (v(VANA)-v(DVDD))/0.6)", "min((3.0*v(EN3)-v(DVDD))*5, (v(U7I)-v(DVDD))/0.6)")
    r("BDV VANA DVDD", "RU7 VANA U7I 4.7\nCU7 U7I CU8 8u\nRCU CU8 0 5m\nBDV U7I DVDD"); r("DRD DVDD VANA DB", "DRD DVDD U7I DB"); r("DRS DVDD VANA DS", "DRS DVDD U7I DS")
    r("CVA VANA CVX 2u", "CVA VANA CVX 0.9u")
    if vpwr_dreno: r("RBT VBT 0 60\n", f"RBT VBT 0 60\nBQV VBT 0 I = (time > {k.get('ta', 15e-3)} ? 1 : 0)*v(VBT)/300\n")
    open(f, "w", encoding="latin1").write(t); return f

if __name__ == "__main__":
    P = c8.P
    L = [z("nom", fin=25e-3, ta=24e-3, tref=18e-3), z("peor", fin=25e-3, ta=24e-3, tref=18e-3, i=25e-3, **P), z("corte", vbt=4.10, fin=25e-3, ta=24e-3, tref=18e-3, i=25e-3, **P),
         z("t0", fin=22e-3, ta=21e-3, i=25e-3, vtc=.65, bfc=300, tc="80n"), z("t1", fin=22e-3, ta=21e-3, i=25e-3, vtc=1.45, bfc=60, tc="120n"),
         z("apagar", ev="apagar", fin=45e-3, tref=11e-3), z("apagar_i0", ev="apagar", fin=45e-3, i=.2e-3, tref=11e-3),
         z("pilas", vpwr_dreno=True, ev="bateria", fin=45e-3, tref=11e-3), z("pilas_i0", vpwr_dreno=True, ev="bateria", fin=45e-3, i=.2e-3, tref=11e-3)]
    L += [z(f"re{m}", en=f"15m 3.3 15.001m 0 {15+m}m 0 {15+m}.001m 3.3", fin=(32+m)*1e-3, tref=11e-3, i=10e-3) for m in (1, 5, 15, 50)]
    L += [z("f_" + a, ev=a, fin=30e-3, tref=11e-3) for a in ("neg_corto", "pos_corto", "neg_abierto", "pos_abierto", "inv_para", "inv_corto", "dig_corto", "q7_corto", "q8_abierto", "neg_muerto")]
    print(" ".join(L))
