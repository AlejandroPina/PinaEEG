"""Uso: analiza_bloqueo.py *.txt. U4 se apaga por debajo de 0,97 V en PWR_EN; U5, por debajo de 0,5 V en AN_ON."""
import sys
for f in sys.argv[1:]:
    d = [list(map(float, l.split())) for l in open(f) if l.strip()]
    cae = lambda col, v: next((f"{r[0]:.2f}" for r in d if r[col] < v), "no")
    print(f"{f[:-4]:22s} sin cargador: PWR_EN {d[0][1]:.2f} V, AN_ON {d[0][3]:.2f} V | U4 apagado desde {cae(1,.97)} V, U5 desde {cae(3,.5)} V | con 5 V: {min(d, key=lambda r: abs(r[0]-5))[1]:.3f} / {min(d, key=lambda r: abs(r[0]-5))[3]:.3f} V")
