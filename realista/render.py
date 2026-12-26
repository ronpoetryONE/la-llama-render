import sys, os, argparse, time, importlib.util, fcntl, subprocess
R = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(R, 'lib'), os.path.join(R, 'planos')]
a = argparse.ArgumentParser()
a.add_argument('plano')
a.add_argument('--cuadros')
a.add_argument('--todo', action='store_true')
a.add_argument('--prueba', action='store_true')
a.add_argument('--escala', type=int)
a.add_argument('--muestras', type=int)
a.add_argument('--salida')
a.add_argument('--guardar')
a.add_argument('--paso', type=int)
a.add_argument('--parte', default='0/1')
a.add_argument('--hilos', type=int, default=0)
a.add_argument('--simular', action='store_true')
a.add_argument('--lista')
a = a.parse_args()
os.environ['PLANO'] = a.plano
if not a.simular and (not a.todo) and (not a.guardar) and (not os.environ.get('GITHUB_ACTIONS')) and (not os.environ.get('LOCAL')):
    sys.path.insert(0, os.path.join(R, 'herramientas'))
    try:
        import remoto
        v = sys.argv[1:]
        sal = a.salida or f'/tmp/pruebas/{a.plano}'
        if '--salida' in v:
            k = v.index('--salida')
            del v[k:k + 2]
        c = remoto.pedir([x for x in v if not x.startswith('--salida=')], sal, a.plano)
        if c is not None:
            sys.exit(c)
    except Exception as e:
        print('prueba remota fallida, se dibuja aqui:', e)

def turno():
    d = '/tmp/turnos_render'
    os.makedirs(d, exist_ok=True)
    while True:
        for i in range(int(os.environ.get('TURNOS', '2'))):
            f = open(f'{d}/{i}', 'w')
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return f
            except BlockingIOError:
                f.close()
        time.sleep(0.5)
_t = turno()
t0 = time.time()
import bpy, nucleo as K
P = next((p for p in K.PLAN['planos'] if p['id'] == a.plano))
n = P['n']
sp = importlib.util.spec_from_file_location(a.plano, os.path.join(R, 'planos', a.plano + '.py'))
M = importlib.util.module_from_spec(sp)
s = K.nueva(n)
sp.loader.exec_module(M)
M.construir(s, n)
s = bpy.context.scene
if a.simular:
    print(f'{a.plano}: simulado en {time.time() - t0:.0f} s')
    sys.exit()
aj = getattr(M, 'AJUSTES', {})
s.cycles.samples = a.muestras or (8 if a.prueba else aj.get('muestras', 40))
s.render.resolution_percentage = a.escala or (45 if a.prueba else 100)
if a.hilos:
    s.render.threads_mode = 'FIXED'
    s.render.threads = a.hilos
if a.guardar:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.guardar))
paso = a.paso or aj.get('paso', P['paso'])
if a.todo:
    cs = sorted(set(list(range(1, n + 1, paso)) + [n]))
    i, k = map(int, a.parte.split('/'))
    cs = cs[i::k]
else:
    cs = [int(x) for x in (a.cuadros or f'1,{n // 2},{n}').split(',')]
if a.lista:
    cs = [int(x) for x in a.lista.split(',')]
sal = a.salida or f'/tmp/pruebas/{a.plano}'
os.makedirs(sal, exist_ok=True)
print(f'{a.plano}: escena lista en {time.time() - t0:.1f} s, {len(cs)} cuadros', flush=True)
fs = []
for c in cs:
    f = os.path.join(sal, f'{c:05d}.png')
    fs.append(f)
    if a.todo and os.path.exists(f) and (os.path.getsize(f) > 1000):
        continue
    t = time.time()
    s.render.motion_blur_position = 'END' if c + 1 in list(s.get('cortes', ())) else 'START'
    s.frame_set(c)
    tmp = f[:-4] + '.tmp.png'
    s.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    os.replace(tmp, f)
    print(f'{a.plano} cuadro {c}/{n} {time.time() - t:.1f} s', flush=True)
if not a.todo and len(fs) > 1:
    h = f'{sal}/hoja.jpg'
    col = min(3, len(fs))
    inp = sum((['-i', f] for f in fs), [])
    fil = len(fs) // col + (len(fs) % col > 0)
    lay = '|'.join(('+'.join(['w0'] * (i % col) or ['0']) + '_' + ('+'.join(['h0'] * (i // col)) or '0') for i in range(len(fs))))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', f'xstack=inputs={len(fs)}:layout={lay}:fill=black', '-q:v', '3', h])
    print('hoja:', h)
