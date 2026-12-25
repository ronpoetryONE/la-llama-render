"""Corre en Actions: dibuja las tareas [{plano, parte}] y sube cada una como un tar al Release apenas termina."""
import json, os, subprocess, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mal=0
for t in json.load(open(sys.argv[1])):
    d=f"/tmp/c/{t['plano']}"; n=f"{t['plano']}-{t['parte'].replace('/','de')}-{t['version']}.tar"
    print('::group::'+n,flush=True)
    r=subprocess.run([sys.executable,'-u',f'{R}/render.py',t['plano'],*(['--cuadros',t['cuadros']] if t.get('cuadros') else ['--todo','--parte',t['parte']]),*(['--paso',str(t['paso'])] if t.get('paso') else []),*(['--muestras',str(t['muestras'])] if t.get('muestras') else []),*(['--escala',str(t['escala'])] if t.get('escala') else []),'--salida',d])
    if r.returncode: mal=1; print('FALLO',n,flush=True); continue
    subprocess.run(['tar','-cf',f'/tmp/{n}','-C','/tmp/c',t['plano']],check=True)
    for i in range(3):
        if subprocess.run(['gh','release','upload','cuadros-la-llama',f'/tmp/{n}','--clobber','-R',os.environ['GITHUB_REPOSITORY']]).returncode==0: break
    subprocess.run(['rm','-rf',d,f'/tmp/{n}']); print('::endgroup::',flush=True)
sys.exit(mal)
