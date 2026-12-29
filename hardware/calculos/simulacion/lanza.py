"""Uso: lanza.py procesos lista_de_cir. Solo da 'ok' si llega al tiempo final y escribe el resultado."""
import os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
def r(f):
    s = time.time(); n = f[:-4]
    if os.path.exists(n + ".txt"): os.remove(n + ".txt")
    with open(n + ".log", "w") as h:
        try: rc = subprocess.run([sys.executable, "-I", "ng.py", f], stdout=h, stderr=h, timeout=5400).returncode
        except subprocess.TimeoutExpired: rc = "TIEMPO"
    l = open(n + ".log", errors="replace").read()
    mal = re.findall(r".*(?:too small|abort|memory required|cannot recover).*", l)
    ok = rc == 0 and not mal and os.path.exists(n + ".txt")
    print(f, rc, f"{time.time()-s:.0f}s", "ok" if ok else "FALLO " + str(mal[:1]), flush=True)
with ThreadPoolExecutor(int(sys.argv[1])) as p: list(p.map(r, sys.argv[2:]))
