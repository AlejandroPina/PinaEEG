"""Los 54 casos analogicos de la v0.84, con Q9 corregido (casos_v085_inversor.py) y R176 = 2,2k de VNEG_F a masa. Repite la lista de casos_v084_analogica.py, sin copiarla.
Uso: python casos_v086_analogica.py ; python lanza.py 14 z_x_*.cir ; python analiza_v086.py z_x_*.txt"""
import textwrap, casos_v08 as c8, casos_v084_analogica as c84
_x = c84.x
def x(n, r176=2200, **k):
    f = _x(n, **k); t = open(f, encoding="latin1").read()
    def r(a, b):
        nonlocal t; assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    if k.get("q9", "si") == "si":
        r("MQ9 NEG 0 NQ NQ AO34\n", "MQ9 NEG 0 NQ NQ AO34 W=1 L=1\n"); r("Kp=20 Rd=0.02 Cgso=600p Cgdo=70p)\nDQ9", "Kp=20 Rd=0.02 Cgso=580p Cgdo=50p Is=1e-30)\nCDSQ NEG NQ 25p\nDQ9")
    r("RNI CN1 0 5m\n", f"RNI CN1 0 5m\nR176 NIN 0 {r176}\n"); open(f, "w", encoding="latin1").write(t); return f
if __name__ == "__main__":
    exec(textwrap.dedent(open("casos_v084_analogica.py", encoding="utf8").read().split('if __name__ == "__main__":')[1]), {"x": x, "c8": c8})
