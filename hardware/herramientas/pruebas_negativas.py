"""Mueve una patilla a otra red en la netlist y comprueba que verificar.py lo detecta. Uso: python pruebas_negativas.py salidas/PinaEEG.net carpeta_temporal"""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T, S = open(sys.argv[1], encoding="utf8").read(), sys.argv[2]
def nodo(ref, pin):
    m = list(re.finditer(r'\(node\s+\(ref "%s"\)\s+\(pin "%s"\)(?:[^()]|\([^()]*\))*\)' % (ref, pin), T)); assert len(m) == 1, (ref, pin, len(m)); return m[0].group()
def mueve(ref, pin, b):
    x = nodo(ref, pin); u = T.replace(x, ""); i = u.index("(nets"); k = i + re.search(r'\(name "%s"\)' % re.escape(b), u[i:]).end(); return u[:k] + x + u[k:]
def valor(ref, v):
    u, n = re.subn(r'(\(ref "%s"\)\s+\(value ")[^"]*' % ref, lambda m: m.group(1) + v, T, count=1); assert n == 1, ref; return u
RED = """J2.1 GND;Q6.1 BAT_F;Q6.4 VBAT;Q6.5 BAT_P;SW1.2 BAT_P;SW1.3 VBAT;D12.1 VBAT;U3.1 AN_ON;U3.6 PWR_EN;U3.3 OVP;R7.1 VBAT;D13.1 GND;D14.2 VBAT;C97.1 VBAT;C97.2 UV;SW4.2 KICK;SW4.1 VPWR;R141.1 VBAT
U4.2 VBAT;U4.2 VPWR;U4.3 VBAT;U4.5 +3V3;U4.1 GND;R12.1 VPWR;U14.1 VBAT;U14.3 PWR_EN;U14.4 VSYS;D10.1 VBAT;D10.2 GND;U17.1 VPWR;U17.3 VBAT;U17.6 VBAT;U17.5 PW_CT;U16.6 AN_ON;U16.4 +3V3;U16.5 VPWR;U16.3 VBAT;R142.1 VPWR;R144.1 +3V3
U5.3 AN_EN;R111.1 VBAT;R96.1 +3V3;D15.1 OVP_TEST;D15.2 OVP;R145.2 AN_ON;Q7.3 N2V5_REG;Q8.1 CL_G;R104.1 VANA;R78.1 VSYS;U12.3 VANA;R175.1 VANA;R175.2 +3V3;D20.2 GND;D20.1 VNEG_F;R177.2 INV_IN;R177.1 VSYS;R73.1 VANA;U19.3 INV_S;U19.4 INV_IN;U19.5 VSYS;U19.5 VBAT;U19.1 IMON_F;U20.5 VSYS;U20.5 +3V3;U20.3 IMON_F;U20.4 IMON;U20.1 ILIM_N;U20.6 WINB;U20.6 AN_ON;D23.1 WINB;D23.2 PWR_EN;D24.1 WINB;D24.2 AN_ON;D24.1 GND;R179.1 VSYS;R180.1 GND;C109.1 IMON;R178.1 GND;D21.1 GND;TP29.1 INV_IN;TP32.1 AN_EN;TP33.1 AN_ON;TP34.1 INV_S;TP35.1 IMON;TP36.1 INV_IN;TP37.1 INV_S;D21.2 VNEG;R176.2 VNEG;R176.1 -2V5A;TP12.1 VNEG_Q;C77.2 VNEG;C108.1 WINB;U15.2 ~{ADS_DRDY};U15.8 ADS_DVDD
R118.2 -2V5A;R148.2 GND;R117.1 ADS_DVDD;D16.1 GND;D16.2 -2V5A;C105.1 -2V5A;R115.1 -2V5A;R10.2 VBAT_SNS;R149.1 VBAT;U9.38 AN_EN;U9.6 P25_SNS;U2.9 GND_USB;C56.2 GND;C51.2 GND;D1.3 -2V5A;U8.23 GND;R139.1 P_REF;R121.2 P1N;R153.1 E3N;R161.2 IN1P;R169.1 E_REF;R136.2 IN6P;R167.1 E7P;R38.1 E8P;D22.3 -2V5A;Q9.1 VNEG;Q9.2 VNEG;Q9.3 VNEG_Q;R75.1 VNEG;R170.2 E_BIAS;R158.2 IN8N;R150.2 VANA;R150.1 GND;U18.1 PWR_EN;U18.3 PWIN;U18.4 NWIN;U18.6 AN_ON;D18.1 AN_EN;D19.1 GND;D19.2 AN_ON;U18.5 VANA;R171.1 P2V5_REG;R173.1 VANA;R174.2 GND;D17.1 GND;C74.1 VANA""".replace("\n", ";").split(";")
VAL = "R177=1;R177=4.7 2W;R178=10;C109=100n;R181=10k;R182=100k;R179=57.6k 0.1%;D23=BAT54W;D24=BAT54W;U19=INA180B1DBV;R5=100k;R14=25.5k 1%;R142=10k 0.1%;R144=10k;C99=1n;R73=4.7 1W;R176=22k;R78=10 1W;R175=0;R175=10;Q9=AO3407A;R136=150k 0.1%;R168=0;R38=0;R19=47;D20=B5819W;C108=10n;C77=10u;Q6=AO3407A;R10=1M 1%;R118=150k;R146=0;R121=0;R155=0;R170=75k 0.1%;R24=2.2k 1%;R40=2.2k 1%;C72=100n;C96=10n;C97=100n;C74=10u;R150=10k;R171=75k 0.1%;D19=BAT54W;R174=80.6k 0.1%;R78=10;D16=B5819W".split(";")
DNP = "R131 R161 R31 R162 R21 R155 R40 R139 D1 D3 -R133 -R163 -R33 -R134,-R164,-R34,-R135 -R135,-R165,-R35 -J23".split()
def monta(c):
    """R131: deja sin montar una pieza montada. -R133: monta una que no lo estaba."""
    u = T
    for r in c.split(","):
        i = u.index(f'(ref "{r.lstrip("-")}")', u.index("(components")); j = u.find("(comp\n", i); j = u.index("(libparts") if j < 0 else j; b = u[i:j]; q = re.compile(r'\(property\s+\(name "dnp"\)\s*\)')
        if r[0] == "-": b, k = q.subn("", b); assert k == 1, (r, k)
        else: assert not q.search(b), r; k = b.index("(property"); b = b[:k] + '(property (name "dnp"))' + b[k:]
        u = u[:i] + b + u[j:]
    return u
def prueba(c):
    if c in DNP: u = monta(c)
    elif " " in c and "=" not in c: p, b = c.split(" "); u = mueve(*p.split("."), b)
    else: u = valor(*c.split("="))
    f = Path(S) / ("neg_" + re.sub(r"\W", "_", c) + ".net"); f.write_text(u, encoding="utf8")
    r = subprocess.run([sys.executable, str(Path(__file__).with_name("verificar.py")), str(f)], capture_output=True, text=True, encoding="utf8", errors="replace"); f.unlink()
    return c, r.returncode != 0 and r.stderr.startswith("ERROR"), r.stderr.strip()[:90]
b = subprocess.run([sys.executable, str(Path(__file__).with_name("verificar.py")), sys.argv[1]], capture_output=True, text=True, encoding="utf8", errors="replace")
if b.returncode: sys.exit("La netlist sin tocar ya da error: la prueba no vale. " + b.stderr[:300])
with ThreadPoolExecutor(8) as ex: R = list(ex.map(prueba, RED + VAL + DNP))
for c, ok, e in R:
    if not ok: print("NO DETECTADO", c, e)
print(f"{sum(o for _, o, _ in R)} de {len(R)} fallos provocados, detectados"); sys.exit(not all(o for _, o, _ in R))
