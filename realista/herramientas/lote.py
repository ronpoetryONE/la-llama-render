"""Corre en Actions: dibuja las tareas [{plano, parte, version}] en /tmp/c/PXX; el flujo entrega esa carpeta como artefacto."""
import json, os, subprocess, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); mal=0
for t in json.load(open(sys.argv[1])):
    print('::group::',t['plano'],t['parte'],flush=True)
    c=[sys.executable,'-u',f'{R}/render.py',t['plano'],'--todo','--parte',t['parte'],'--salida',f"/tmp/c/{t['plano']}"]
    for k in('paso','muestras','escala'):
        if t.get(k): c+=[f'--{k}',str(t[k])]
    if subprocess.run(c).returncode: mal=1; print('FALLO',t,flush=True)
    print('::endgroup::',flush=True)
sys.exit(mal)
