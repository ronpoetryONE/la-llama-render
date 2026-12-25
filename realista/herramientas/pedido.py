"""Corre en Actions: dibuja la prueba descrita en pedido.json y deja cuadros y registro en /tmp/sale."""
import json, os, subprocess, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); t=json.load(open(sys.argv[1])); os.makedirs('/tmp/sale',exist_ok=True)
r=subprocess.run([sys.executable,'-u',f'{R}/render.py',*t['args'],'--salida','/tmp/sale'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
open('/tmp/sale/registro.txt','w').write(r.stdout); open('/tmp/sale/codigo.txt','w').write(str(r.returncode)); print(r.stdout[-6000:])
