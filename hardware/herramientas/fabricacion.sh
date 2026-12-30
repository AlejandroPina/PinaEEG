#!/usr/bin/env bash
# Genera lo necesario para pedir presupuesto: Gerbers, taladros, posiciones, lista JLCPCB e imágenes. No modifica la placa.
set -eo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-python}"; KICAD="${KICAD:-C:/Program Files/KiCad/10.0}"; CLI="$KICAD/bin/kicad-cli.exe"; F=fabricacion
grep -q "TPS62933FDRL" PinaEEG.kicad_pcb || { echo "La placa no corresponde al esquema actual: hay que rehacerla antes de generar la fabricación"; exit 1; }
rm -rf $F/gerbers; mkdir -p $F/gerbers
"$CLI" pcb export gerbers --no-protel-ext --subtract-soldermask -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts -o $F/gerbers/ PinaEEG.kicad_pcb >/dev/null &
"$CLI" pcb export drill --format excellon --excellon-separate-th --generate-map --map-format gerberx2 -o $F/gerbers/ PinaEEG.kicad_pcb >/dev/null &
"$CLI" pcb export pos --format csv --units mm --side front --exclude-dnp -o $F/pos.csv PinaEEG.kicad_pcb >/dev/null &
"$KICAD/bin/python.exe" herramientas/revisar_masas.py PinaEEG.kicad_pcb 2>/dev/null
"$KICAD/bin/python.exe" herramientas/revisar_conectores.py 2>/dev/null
"$CLI" pcb drc --severity-all --schematic-parity -o salidas/DRC.rpt PinaEEG.kicad_pcb >/dev/null &
"$CLI" pcb render --side top -w 2200 --height 1450 --zoom 1.5 -o salidas/PinaEEG_placa_superior.png PinaEEG.kicad_pcb >/dev/null &
"$CLI" pcb render --side bottom -w 2200 --height 1450 --zoom 1.5 -o salidas/PinaEEG_placa_inferior.png PinaEEG.kicad_pcb >/dev/null &
"$CLI" pcb export pdf --mode-multipage --scale 0 -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Fab --common-layers Edge.Cuts -o salidas/PinaEEG_placa.pdf PinaEEG.kicad_pcb >/dev/null &
wait
"$PY" herramientas/presupuesto.py
