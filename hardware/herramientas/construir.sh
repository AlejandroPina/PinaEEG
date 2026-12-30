#!/usr/bin/env bash
# Regenera el esquema y lo comprueba. PY = Python 3; KICAD = carpeta de instalación de KiCad 10.
set -e
cd "$(dirname "$0")"
PY="${PY:-python}"; KICAD="${KICAD:-C:/Program Files/KiCad/10.0}"; CLI="$KICAD/bin/kicad-cli.exe"
"$PY" generar_huellas.py
"$PY" generar_esquema.py "$KICAD/share/kicad/symbols"
cd ..; mkdir -p salidas
"$CLI" sch upgrade PinaEEG.kicad_sch
"$CLI" sym upgrade pinabio.kicad_sym
"$CLI" sch erc --severity-all --exit-code-violations -o salidas/ERC.rpt PinaEEG.kicad_sch
"$CLI" sch export netlist -o salidas/PinaEEG.net PinaEEG.kicad_sch
sed -i -E 's#\(source "[^"]*[\\/]([^"\\/]+)"\)#(source "\1")#' salidas/PinaEEG.net   # sin rutas personales
"$PY" herramientas/verificar.py salidas/PinaEEG.net
"$CLI" sch export pdf -o salidas/PinaEEG_esquema.pdf PinaEEG.kicad_sch
"$CLI" sch export bom --exclude-dnp --group-by 'Value,Footprint,MPN' --fields 'Reference,${QUANTITY},Value,Footprint,MPN,Fabricante,Proveedor,LCSC' --labels 'Ref,Cantidad,Valor,Huella,Referencia,Fabricante,Proveedor,LCSC' -o salidas/BOM.csv PinaEEG.kicad_sch
