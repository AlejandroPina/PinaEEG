"""Ejecuta un .cir con ngspice.dll de KiCad. Uso: python -I ng.py archivo.cir"""
import ctypes as c, os, sys
K = r"C:\Program Files\KiCad\10.0"
os.add_dll_directory(K + r"\bin")
ng = c.CDLL(K + r"\bin\ngspice.dll")
CH = c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
ST = c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
EX = c.CFUNCTYPE(c.c_int, c.c_int, c.c_bool, c.c_bool, c.c_int, c.c_void_p)
def pr(s, i, u):
    t = s.decode("latin1")
    print(t, flush=True); return 0
def ex(st, im, q, i, u):
    print("SALIDA ngspice", st, flush=True); os._exit(st if st else 0)
cbs = CH(pr), ST(lambda s, i, u: 0), EX(ex)
ng.ngSpice_Init(cbs[0], cbs[1], cbs[2], None, None, None, None)
def cmd(s): return ng.ngSpice_Command(s.encode())
for m in "analog digital xtradev xtraevt table tlines".split():
    p = K + rf"\lib\ngspice\{m}.cm"
    b = c.create_unicode_buffer(400); c.windll.kernel32.GetShortPathNameW(p, b, 400)
    cmd("codemodel " + b.value.replace("\\", "/"))
cmd("set ngbehavior=psa"); cmd("set num_threads=1")
cmd("source " + sys.argv[1].replace("\\", "/"))
sys.stdout.flush(); os._exit(0)
