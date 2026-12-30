"""Genera las huellas propias de PinaEEG a partir de las cotas de los planos del fabricante."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "pinabio.pretty"
OUT.mkdir(exist_ok=True)


def rect(x1, y1, x2, y2, layer, w):
    return f'  (fp_rect (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))'


def line(x1, y1, x2, y2, layer, w):
    return f'  (fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid)) (layer "{layer}"))'


def text(kind, t, x, y, layer):
    return f'  (property "{kind}" "{t}" (at {x:.3f} {y:.3f} 0) (layer "{layer}") (effects (font (size 1 1) (thickness 0.15))))'


def write(name, descr, attr, body, box, silk=True, c=0.5):
    x1, y1, x2, y2 = box
    out = [f'(footprint "{name}"', '  (version 20241229)', '  (generator "pinaeeg")', '  (layer "F.Cu")', f'  (descr "{descr}")',
           text("Reference", "REF**", (x1 + x2) / 2, y1 - 1.5, "F.SilkS"), text("Value", name, (x1 + x2) / 2, y2 + 1.5, "F.Fab"),
           f'  (attr {attr})', rect(x1, y1, x2, y2, "F.Fab", 0.1), rect(x1 - c, y1 - c, x2 + c, y2 + c, "F.CrtYd", 0.05)]
    if silk:
        out.append(rect(x1 - .11, y1 - .11, x2 + .11, y2 + .11, "F.SilkS", 0.12))
    (OUT / f"{name}.kicad_mod").write_text("\n".join(out + body) + "\n)\n", encoding="utf8", newline="\n")


# TI DLA0010A, plano 4223750/D (vista superior)
smd = lambda n, x, y, w: f'  (pad "{n}" smd roundrect (at {x} {y}) (size {w} 0.25) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.2) (solder_mask_margin 0.05))'
p = [smd(i + 1, -0.9, -1 + 0.5 * i, 0.6) for i in range(5)]
p += [smd(6, 0.75, 1, 0.9), smd(7, 0.75, 0.5, 0.9), smd(8, 0.55, 0, 1.3), smd(9, 0.75, -0.5, 0.9), smd(10, 0.75, -1, 0.9)]
p += [line(-1, -1.61, 1, -1.61, "F.SilkS", .12), line(-1, 1.61, 1, 1.61, "F.SilkS", .12),
      '  (fp_circle (center -1.5 -1.4) (end -1.4 -1.4) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))']
write("Texas_DLA0010A_VSON-HR-10_2x3mm_P0.5mm", "TI DLA0010A VSON-HR 10, plano 4223750/D", "smd", p, (-1.2, -1.5, 1.2, 1.5), silk=False, c=0.25)

# TI DW0016B, plano 4221009/B, opcion HV / ISOLATION: 8,1 mm entre lados (la huella IPC normal deja 7,3 mm)
p = []
for i in range(8):
    y = -4.445 + 1.27 * i
    for n, x in ((i + 1, -4.875), (16 - i, 4.875)):
        p.append(f'  (pad "{n}" smd roundrect (at {x} {y:.3f}) (size 1.65 0.6) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.08))')
p += [line(-3.75, -5.26, 3.75, -5.26, "F.SilkS", .12), line(-3.75, 5.26, 3.75, 5.26, "F.SilkS", .12),
      '  (fp_circle (center -6.1 -4.445) (end -5.95 -4.445) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))']
write("Texas_DW0016B_SOIC-16W_HV", "TI DW0016B SOIC-16 ancho, opcion de alto aislamiento 8.1 mm", "smd", p, (-5.7, -5.15, 5.7, 5.15), silk=False, c=0.25)

# Vishay VOL618A rev. 1.9, pag. 7: 8,2 mm libres entre lados
p = [f'  (pad "{n}" smd roundrect (at {x} {y}) (size 1.3 0.9) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.1))'
     for n, x, y in ((1, -4.75, -1.27), (2, -4.75, 1.27), (3, 4.75, 1.27), (4, 4.75, -1.27))]
p += [line(-3.75, -2.17, 3.75, -2.17, "F.SilkS", .12), line(-3.75, 2.17, 3.75, 2.17, "F.SilkS", .12),
      '  (fp_circle (center -5.8 -1.27) (end -5.65 -1.27) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))']
write("Vishay_LSOP-4_VOL618A", "Vishay LSOP-4 largo, 8.2 mm entre lados. No pasar pistas por debajo", "smd", p, (-5.4, -2.05, 5.4, 2.05), silk=False, c=0.25)

# Traco TRV 2M, SIP9 de una salida, plano rev. 2026-11-06. Visto desde arriba con la patilla 1 a la izquierda; sin patilla 8
p = [f'  (pad "{n}" thru_hole {"rect" if n == 1 else "circle"} (at {x} 0) (size 1.5 1.5) (drill 0.9) (layers "*.Cu" "*.Mask"))'
     for n, x in ((1, 0), (2, 2), (7, 12), (9, 16))]
p.append(line(7, -2.3, 7, 7.6, "Dwgs.User", .15))
write("Converter_DCDC_TRACO_TRV2M_Single", "Traco TRV 2M SIP9, 19.6x9.9x12.5 mm. 8.5 mm entre lados. No pasar pistas por debajo", "through_hole", p, (-1.8, -2.3, 17.8, 7.6))

# P1 Technologies 36619-50 rev. H. Borde de placa sugerido en x = 12.4: deja 1 mm hasta el cobre de las patillas de sujecion.
p = ['  (pad "1" thru_hole circle (at 0 0) (size 2.7 2.7) (drill 1.7) (layers "*.Cu" "*.Mask"))']
for y in (-2.5, 2.5):
    p.append(f'  (pad "" thru_hole oval (at 10.2 {y}) (size 2.3 1.5) (drill oval 1.5 0.8) (layers "*.Cu" "*.Mask"))')
p.append(line(12.4, -4, 12.4, 4, "Dwgs.User", .15))
p.append(line(1.9, -3.31, 11.3, -3.31, "F.SilkS", .12))
p.append(line(1.9, 3.31, 11.3, 3.31, "F.SilkS", .12))
write("Touchproof_P1_36619", "Jack touchproof 1.5 mm en angulo, plano 36619-50 rev. H. No apto para soldadura por ola", "through_hole", p, (-1.65, -3.2, 17.4, 3.2), silk=False)
# XKB SS-12D10L5, plano X-SS-12D10L5 rev. A1: patillas de 1,3 x 0,8 mm cada 4,70 mm, cuerpo 13,0 x 6,8 mm. Patilla 2 = comun
p = [f'  (pad "{n}" thru_hole {"rect" if n == 1 else "circle"} (at {x} 0) (size 2.8 2.8) (drill 1.7) (layers "*.Cu" "*.Mask"))' for n, x in ((1, -4.7), (2, 0), (3, 4.7))]
write("XKB_SS-12D10L5", "Interruptor deslizante SPDT de 3 A, plano XKB X-SS-12D10L5 rev. A1", "through_hole", p, (-6.5, -3.4, 6.5, 3.4))
print("huellas:", len(list(OUT.glob("*.kicad_mod"))))
