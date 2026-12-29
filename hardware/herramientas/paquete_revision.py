"""Crea revision/PinaEEG_revision.md y un ZIP con todo lo necesario para que revise el diseño otra persona o IA.

Uso: python paquete_revision.py   (después de construir.sh y fabricacion.sh)
"""
import re
import zipfile
from pathlib import Path

from sexp import parse

HW = Path(__file__).resolve().parent.parent
OUT = HW / "revision"
OUT.mkdir(exist_ok=True)
lee = lambda p: (HW / p).read_text(encoding="utf8")
doc = parse(lee("salidas/PinaEEG.net"))
sec = {x[0]: x for x in doc if isinstance(x, list)}
g = lambda x, k: next((y[1] for y in x if isinstance(y, list) and y[0] == k), "")
orden = lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))
pines, redes = {}, {}
for n in sec["nets"][1:]:
    nom = g(n, "name").split("/")[-1]
    for y in n:
        if isinstance(y, list) and y[0] == "node":
            ref, pin = g(y, "ref"), g(y, "pin")
            fun = g(y, "pinfunction").removesuffix("_" + pin)
            nc = nom.startswith("unconnected")
            pines.setdefault(ref, []).append((pin, fun, "(sin conectar)" if nc else nom))
            if not nc:
                redes.setdefault(nom, []).append(f"{ref}.{pin}")
comp = {}
for c in sec["components"][1:]:
    pr = {g(p, "name"): g(p, "value") for p in c if isinstance(p, list) and p[0] == "property"}
    comp[g(c, "ref")] = (g(c, "value"), g(c, "footprint").split(":")[-1], pr.get("MPN", ""), "dnp" in pr)
dos, varios = [], []
for r in sorted(comp, key=orden):
    v, h, m, dnp = comp[r]
    ps = sorted(pines.get(r, []), key=lambda t: (len(t[0]), t[0]))
    marca = " **[SIN MONTAR]**" if dnp else ""
    if len(ps) == 2:
        dos.append(f"| {r} | {v}{marca} | {ps[0][2]} | {ps[1][2]} | {m} |")
    else:
        varios.append(f"**{r}** — {v}, {m or 'sin referencia'}, {h}{marca}  \n" + "; ".join(f"{a}{'/' + f if f and f != a else ''} → {n}" for a, f, n in ps) + "\n")
baja = lambda t: re.sub(r"^(#+) ", lambda k: "#" * min(6, len(k[1]) + 2) + " ", t, flags=re.M)      # títulos dos niveles más abajo
limpia = lambda t: re.sub(r"!\[[^\]]*\]\([^)]*\)\n*", "", re.sub(r"(?<!!)\[([^\]]+)\]\((?!http)[^)]*\)", r"\1", t))
inserta = lambda p: baja(limpia((HW / p).read_text(encoding="utf8"))).strip()
drc = re.findall(r"\*\* Found (\d+) ([^*]+) \*\*", lee("salidas/DRC.rpt"))

PIDE = """# Revisión del diseño PinaEEG v0.2

## 1. Instrucciones para quien revisa

Actúa como ingeniero electrónico sénior con experiencia en EEG, señales de microvoltios, seguridad eléctrica médica y fabricación de placas. Revisa este diseño **de forma crítica**. No está fabricado ni probado: buscamos errores antes de gastar dinero. No nos interesan los elogios ni un resumen de lo que ya sabemos.

**Archivos del paquete**

1. `PinaEEG_revision.md`: este documento. Incluye **todas las conexiones en texto** (sección 6). Si un dibujo y el texto no coinciden, avisa.
2. `PinaEEG_esquema.pdf`: esquema.
3. `PinaEEG_placa.pdf`: las cuatro capas de cobre y la colocación.
4. `PinaEEG_placa_superior.png` y `PinaEEG_placa_inferior.png`: vistas 3D.

**Reglas**

- Empieza diciendo qué archivos has podido abrir y cuáles no.
- Contrasta los pines y valores con las hojas de datos oficiales. Cita documento y página o tabla. Si no la has consultado, escribe «de memoria, sin verificar».
- No inventes datos, precios, referencias ni cláusulas de normas. Si falta información, pídela.
- Separa los hechos comprobados de tus opiniones.
- No propongas cambiar decisiones ya tomadas (sección 2) salvo que haya un problema serio; en ese caso, explica cuál.
- Responde en español, con lenguaje claro. Quien lo lee no es ingeniero electrónico.

**Preguntas concretas**

1. ¿Hay algún pin mal conectado o sin conectar que deba estarlo? Comprueba uno a uno U2 (ADuM4160), U3 (BQ24074), U4 (TPS63802), U5 (TPS61023), U6 y U7 (TPS7A20), U8 (ADS1299), U9 (ESP32-S3) y PS1 (THM 3-0511WI).
2. ¿Es correcto el uso de SRB2, INxP/INxN y BIAS para mezclar canales monopolares y bipolares? ¿BIASREF interno, R41 y C50 dan un lazo BIAS estable con 120 kΩ en serie con el electrodo?
3. ¿Son correctos los cálculos de corriente de fallo de la sección 4? ¿Falta alguna avería simple relevante?
4. ¿La barrera de aislamiento es coherente (8 mm, ADuM4160BRIZ, THM 3-0511WI)? ¿Algo la puentea?
5. ¿Secuencia de encendido, niveles lógicos y desacoplos del ADS1299 correctos? ¿Es adecuado C51 (100 µF, X5R, 6,3 V) en VCAP1?
6. **La más importante en esta vuelta.** ¿Valores de cargador, elevador y reductor-elevador correctos? Revisa la simulación de U4 y U5 (sección 5): ¿es sólida la conclusión de que U5 pasa de 5,5 V con poca carga? ¿Es correcto el cambio propuesto (C18 pasa a 3 × 22 µF, R16 a 6,04 kΩ y FB1 a 2,2 Ω)? ¿Hay una solución mejor o algún efecto negativo sobre U6, U7 o el ADS1299?
7. ¿Qué ruido de los convertidores, del ESP32-S3 o de la división de masas puede llegar al EEG? ¿Es mejor un plano de masa único que uno partido y unido en NT1?
8. ¿La protección ESD (TPD4E05U06) sirve aquí? Valora su fuga en potenciales lentos y que los electrodos pueden ser negativos respecto a masa.
9. ¿Algún problema de fabricación, montaje, antena o temperatura?
10. ¿Qué medirías primero en el prototipo, sin conectar a ninguna persona?

**Formato de respuesta**

Primero, un veredicto: «fabricar», «fabricar tras corregir» o «no fabricar». Después esta tabla, de más a menos grave:

| N.º | Gravedad (crítica, alta, media, baja) | Pieza o red | Problema | Prueba (hoja de datos y página, cálculo) | Cambio propuesto | Confianza (0 a 100 %) |
|---|---|---|---|---|---|---|

Termina con: respuestas breves a las 10 preguntas, lo que no has podido comprobar y los tres cambios que harías primero.

## Cambios desde la v0.1

- Electrodos y REF de 4,99 a 62 kΩ, BIAS de 107 a 120 kΩ y condensador diferencial de 470 a 47 pF.
- C50 de 1,5 a 47 nF, por estabilidad de BIAS.
- USB del ESP32 en paralelo y lejos de los convertidores; masa digital bajo el lado digital del ADS1299.
- Q1 y R71: el USB solo se anuncia con el equipo encendido y USB presente.
- U10 (SN74LVC244A), alimentado por ADS_DVDD: aísla las señales de control con el ADS1299 apagado.
- Elevador a 5,33 V con resistencias del 0,1 %.
- Corriente de entrada del cargador corregida: 324 mA típicos.

Busca sobre todo errores introducidos por estos cambios.

**Cambio propuesto y todavía NO aplicado** en el esquema, la placa ni las conexiones de este paquete: el de U5 descrito en la sección 5.

## 2. Decisiones ya tomadas

- Uso no clínico: investigación y neurofeedback. Se diseña sin cerrar la puerta a una certificación futura. Equipo de mesa.
- 8 canales con ADS1299; 2 bipolares montados y otros 2 preparados. Acoplamiento en continua.
- Bluetooth como vía principal y USB con datos y alimentación aislados dentro del equipo.
- ESP32-S3, microSD, batería LiPo y conectores *touchproof* de 1,5 mm.
- Protección por resistencias: 62 kΩ por electrodo y 120 kΩ en BIAS. Límites conocidos en la sección 4. Prototipo solo de banco, sin personas.
- Placa entregada totalmente montada, con un coste orientativo de 300 a 400 €.
- El firmware no existe todavía.

## 3. Arquitectura, piezas y placa
"""
t = [PIDE, inserta("../docs/arquitectura.md"), inserta("../docs/componentes.md"), inserta("README.md"), "## 4. Corriente de fallo en los electrodos", inserta("../docs/seguridad_electrodos.md"),
     "## 5. Simulación de los convertidores", inserta("calculos/simulacion/README.md"),
     "## 6. Conexiones completas", "Generadas a partir del esquema de KiCad. Formato: pin/función → red. GND_USB es la masa del lado externo; GND y GNDA, las del lado de la persona.",
     "### 6.1 Circuitos integrados, conectores y otros", "\n".join(varios),
     "### 6.2 Piezas de dos terminales", "| Ref. | Valor | Terminal 1 | Terminal 2 | Referencia |\n|---|---|---|---|---|\n" + "\n".join(dos),
     "### 6.3 Redes", "\n".join(f"- **{k}**: {', '.join(sorted(v))}" for k, v in sorted(redes.items())),
     "## 7. Comprobaciones hechas", "- ERC de KiCad: 0 avisos.\n- DRC de KiCad: " + "; ".join(f"{a} {b}" for a, b in drc) + ". Las infracciones son avisos de serigrafía.\n"
     "- Ninguna señal corre fuera de su masa (`revisar_masas.py`); solo cruza V5P3_F, la alimentación del regulador analógico.\n- Patillas y medidas de U9, J1 y J3, y patillas de Q1, comparadas con el plano del fabricante.\n- La regla de 8 mm salta si se mete una pista en la barrera.\n- El trazado es automático (Freerouting), salvo el nodo de conmutación de U5 y las vías de masa críticas.\n"
     "- BIAS: solo un modelo lineal propio.\n- Convertidores U4 y U5: simulados con los modelos de TI (sección 5), sin medidas reales.\n- **Sin hacer:** medidas, revisión por un especialista y prueba de las huellas con piezas reales.",
     "## 8. Presupuesto", inserta("fabricacion/PRESUPUESTO.md")]
md = "\n\n".join(t) + "\n"
assert "C:\\" not in md and "Users" not in md and "@" not in md.replace("600R@100MHz", ""), "hay datos personales o rutas"
(OUT / "PinaEEG_revision.md").write_text(md, encoding="utf8", newline="\n")
with zipfile.ZipFile(OUT / "PinaEEG_revision.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.write(OUT / "PinaEEG_revision.md", "PinaEEG_revision.md")
    for f in ("PinaEEG_esquema.pdf", "PinaEEG_placa.pdf", "PinaEEG_placa_superior.png", "PinaEEG_placa_inferior.png"):
        z.write(HW / "salidas" / f, f)
print("componentes", len(comp), "redes", len(redes), "caracteres", len(md))
