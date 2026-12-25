"""Del cuadro dibujado al plano terminado: interpola a 24 cuadros por segundo (RIFE, arquitectura abierta MIT), amplia a 1920x804,
halo optico, vineta, gradacion por acto y grano de pelicula. Escribe un video maestro por plano (H.264 10 bits, casi sin perdida).
  python3 realista/acabado.py P02 [--cuadros realista/cuadros/P02] [--hilos 4] [--limite 48]"""
import sys, os, glob, argparse, subprocess, json, time
import numpy as np, cv2
R=os.path.dirname(os.path.abspath(__file__)); PLAN=json.load(open(f'{R}/plan.json'))
a=argparse.ArgumentParser(); a.add_argument('plano'); a.add_argument('--cuadros'); a.add_argument('--hilos',type=int,default=4); a.add_argument('--limite',type=int); a.add_argument('--salida'); a.add_argument('--sin_margen',action='store_true'); a=a.parse_args()
P=next(p for p in PLAN['planos'] if p['id']==a.plano); d=a.cuadros or f'{R}/cuadros/{a.plano}'
fs=sorted(f for f in glob.glob(f'{d}/[0-9]*.png') if not f.endswith('.tmp.png')); nums=[int(os.path.basename(f)[:5]) for f in fs]; n=min(P['n'],a.limite or 10**9)
assert nums and nums[0]==1 and nums[-1]>=n,(a.plano,'faltan cuadros',nums[:2],nums[-2:],n)
W,H=1920,804; seg=P['ini']
# Ajuste fino por acto: (levantar sombras frias, calidez, saturacion, contraste)
ACTO=(dict(s=(1.03,1.0,.97),l=(.985,1.0,1.02),sat=.98) if seg<101 else dict(s=(1.0,1.0,1.0),l=(.98,1.0,1.025),sat=1.0) if seg<231 else dict(s=(1.01,1.01,.985),l=(.975,1.0,1.03),sat=.97) if seg<385 else dict(s=(.99,1.0,1.01),l=(.965,1.0,1.035),sat=1.03))  # orden BGR
import onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=a.hilos; rife=None
def leer(f): 
    im=cv2.imread(f,cv2.IMREAD_UNCHANGED)[...,:3]; return im.astype(np.float32)/(65535. if im.dtype==np.uint16 else 255.)
def entre(x,y,t):
    global rife
    if rife is None:
        m=f'{R}/recursos/rife/rife49.onnx'
        if not os.path.exists(m):
            os.makedirs(os.path.dirname(m),exist_ok=True); subprocess.run(['curl','-sfL','-o',m,'https://huggingface.co/yuvraj108c/rife-onnx/resolve/main/rife49_ensemble_True_scale_1_sim.onnx'],check=True)
        rife=ort.InferenceSession(m,so,providers=['CPUExecutionProvider'])
    h,w=x.shape[:2]; ph,pw=(-h)%64,(-w)%64
    f=lambda i: np.pad(i[...,::-1],((0,ph),(0,pw),(0,0)),'edge').transpose(2,0,1)[None].copy()
    g=lambda i: np.sqrt(np.clip(i,0,1))   # abre las sombras para que el flujo vea los planos nocturnos
    o=rife.run(None,{'img0':f(g(x)),'img1':f(g(y)),'timestep':np.array([t],np.float32)})[0][0].transpose(1,2,0)[:h,:w,::-1]; return np.clip(o,0,1)**2
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r2=((xx/W-.5)/.5)**2*.62+((yy/H-.5)/.5)**2*.38; VI=(1-.17*np.clip(r2,0,1)**1.4)[...,None]
rng=np.random.default_rng(P['f0'])
def terminar(im):
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4); im=np.clip(im+.28*(im-cv2.GaussianBlur(im,(0,0),1.3)),0,1)
    lum=im@np.array([.0722,.7152,.2126],np.float32); br=im*np.clip((lum-.62)/.38,0,1)[...,None]; p=cv2.resize(br,(W//4,H//4),interpolation=cv2.INTER_AREA)
    halo=.55*cv2.GaussianBlur(p,(0,0),6)+.45*cv2.GaussianBlur(p,(0,0),24); halo=cv2.resize(halo,(W,H),interpolation=cv2.INTER_CUBIC)*np.array([.55,.80,1.0],np.float32); im=1-(1-im)*(1-np.clip(.30*halo,0,1))
    lum=(im@np.array([.0722,.7152,.2126],np.float32))[...,None]; t=np.clip(lum,0,1); im=im*(np.array(ACTO['s'],np.float32)*(1-t)+np.array(ACTO['l'],np.float32)*t); im=lum+(im-lum)*ACTO['sat']; im=im*VI
    g=rng.standard_normal((H*2//3,W*2//3)).astype(np.float32); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC); g=.75*g+.25*cv2.GaussianBlur(g,(0,0),1.6)*3
    im=im+(g*(.0045+.012*np.sqrt(np.clip(t[...,0],0,1))*(1-.55*t[...,0])))[...,None]; return (np.clip(im,0,1)*65535).astype(np.uint16)
sal=a.salida or f'{R}/salida/planos/{a.plano}.mov'; os.makedirs(os.path.dirname(sal),exist_ok=True); tmp=sal.replace('.mov','.tmp.mov')
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr48le','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','11','-pix_fmt','yuv420p10le','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',tmp],stdin=subprocess.PIPE)
t0=time.time(); k=0; A=leer(fs[0]); B=leer(fs[1]) if len(fs)>1 else A
ids=[p['id'] for p in PLAN['planos']]; ix=ids.index(a.plano); TR=PLAN['trans']; hi=0 if a.sin_margen or a.limite else TR.get(a.plano,0)//2; ho=0 if a.sin_margen or a.limite or ix+1>=len(ids) else TR.get(ids[ix+1],0)//2; tot=n+hi+ho
for j in range(tot):
    f=1+j*(n-1)/(tot-1) if (hi or ho) else j+1   # con fundidos, el plano se estira unos cuadros para cubrirlos
    while k<len(nums)-2 and f>=nums[k+1]: k+=1; A,B=B,leer(fs[k+1])
    im=A if abs(f-nums[k])<.04 else B if abs(f-nums[min(k+1,len(nums)-1)])<.04 else entre(A,B,(f-nums[k])/(nums[k+1]-nums[k])); ff.stdin.write(terminar(im).tobytes())
ff.stdin.close(); assert ff.wait()==0; os.replace(tmp,sal); print(f'{a.plano}: {tot} cuadros ({len(nums)} dibujados) en {time.time()-t0:.0f} s -> {sal}')
