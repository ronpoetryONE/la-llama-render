#!/bin/bash
# Simula el cuero de una escena: un proceso por guante, todos a la vez, y una pasada final por si queda alguno.  herramientas/simular.sh S26
cd "$(dirname "$0")/.."; mkdir -p salida/sim; export TURNOS=8
for k in 1 2 3 4; do GUANTE_K=$k timeout 3000 python3 -u render.py $1 --simular > /tmp/sim_$1_$k.log 2>&1 & done; wait
grep -h "simulado\|Error" /tmp/sim_$1_*.log; rm -f salida/sim/provisional*
python3 -u render.py $1 --simular; rm -f salida/sim/provisional*
