#!/usr/bin/env bash
# Coloca, traza e importa. FR = freerouting-executable.jar (2.6.0); TMPR = carpeta temporal.
# ATENCIÓN: sobrescribe PinaEEG.kicad_pcb; se pierden los cambios hechos a mano en la placa.
set -eo pipefail
cd "$(dirname "$0")"
KICAD="${KICAD:-C:/Program Files/KiCad/10.0}"; KP="$KICAD/bin/python.exe"; HW="$(cd .. && pwd -W 2>/dev/null || (cd .. && pwd))"
"$KP" generar_placa.py "$KICAD/share/kicad/footprints" ../salidas/PinaEEG.net 2>&1 | grep -v -i debug
"$KP" importar_trazado.py "$HW/PinaEEG.kicad_pcb" previo 2>&1 | grep -v -i debug
"$KP" -c "import pcbnew,sys; b=pcbnew.LoadBoard(sys.argv[1]); assert pcbnew.ExportSpecctraDSN(b, sys.argv[2])" "$HW/PinaEEG.kicad_pcb" "$TMPR/p.dsn" 2>/dev/null
(cd "$TMPR" && rm -f p.ses && java -jar "$FR" -de p.dsn -do p.ses -mp 30 -mt 1 -da --gui.enabled=false --api_server.enabled=false $FR_OPC > fr.log 2>&1)
"$KP" importar_trazado.py "$HW/PinaEEG.kicad_pcb" "$TMPR/p.ses" 2>&1 | grep -v -i debug
"$KP" revisar_masas.py "$HW/PinaEEG.kicad_pcb" 2>/dev/null
