"""Los 54 casos analogicos con los cambios de la v0.87: R177 (1 ohm) + R73 (3,9) = 4,9 ohm a la entrada de U11 (antes 4,7) y R178 (puente, 1 mohm) en serie con D21. El corte por sobrecorriente no se incluye: es el peor caso.
Uso: python casos_v087_analogica.py ; python lanza.py 14 z_x_*.cir ; python analiza_v086.py z_x_*.txt"""
import textwrap, casos_v08 as c8
from casos_v086_analogica import x as _x
def x(n, **k):
    f = _x(n, **k); t = open(f, encoding="latin1").read()
    assert t.count("RIN VANA VINV 4.7\n") == 1; t = t.replace("RIN VANA VINV 4.7\n", "RIN VANA VINV 4.901\n")  # 4.901 y no 4.9: con 4.9 exactos el integrador se atasca en el salto ideal de U11
    if k.get("d21", True) is True: assert t.count("DK2 NIN 0 DS\n") == 1; t = t.replace("DK2 NIN 0 DS\n", "DK2 NIN DKK DS\nR178 DKK 0 1m\n")
    open(f, "w", encoding="latin1").write(t); return f
if __name__ == "__main__":
    exec(textwrap.dedent(open("casos_v084_analogica.py", encoding="utf8").read().split('if __name__ == "__main__":')[1]), {"x": x, "c8": c8})
