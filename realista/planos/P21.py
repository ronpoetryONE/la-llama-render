"""Huellas. El vientre de una vasija recien torneada gira despacio; la luz rasante descubre las huellas del alfarero en el barro humedo."""
from bloque_c import *
from nucleo import *
AJUSTES=dict(muestras=16)
SONIDOS=[]   # el torno gira callado; el taller va en el ambiente
R0=.075; ALTO=.17
# huellas: (angulo del torno en rad, altura, inclinacion, largo, ancho, hondura, imagen)
HUE=[(-.215,.0950,.42,.0265,.0205,.0010,0),(.075,.1045,.30,.0275,.0210,.0011,1),(.365,.1010,.16,.0250,.0195,.0009,2),(-1.02,.080,.7,.026,.020,.0024,1),(1.05,.070,-.2,.026,.02,.002,0)]
def radio(z): u=z/ALTO; return R0*(.60+.42*math.sin(math.pi*(.10+.80*u))**1.1-.10*max(0,u-.72)**1.0*2.2)
def construir(s,n):
    nz,nf=420,1500; z=np.linspace(0,ALTO,nz+1); f=np.linspace(-math.pi,math.pi,nf,endpoint=False); r=np.array([radio(q) for q in z]); g=np.random.default_rng(3)
    F,Z=np.meshgrid(f,z); Rr=np.repeat(r[:,None],nf,1); hel=Z+.0066*F/(2*math.pi)
    an=np.interp(hel,np.linspace(-.02,ALTO+.02,60),np.convolve(g.normal(size=66),np.ones(7)/7,'valid')[:60]); Rr+=.00050*np.sin(2*math.pi*hel/.0066+an*3)*(.55+.45*np.sin(hel*160+F*1.3))+.0008*np.sin(F*2+1)*np.sin(Z*30)
    for a,h,inc,la,an_,ho,_ in HUE:
        du=((F-a+math.pi)%(2*math.pi)-math.pi)*radio(h); dv=Z-h; x=du*math.cos(inc)+dv*math.sin(inc); y=-du*math.sin(inc)+dv*math.cos(inc); q=np.sqrt((x/(an_*.56))**2+((y+.10*la)/(la*.60))**2); w=np.clip(1-q,0,1); Rr-=ho*np.sin(w*math.pi/2)**1.5; Rr+=ho*.42*np.exp(-((q-1.10)/.17)**2)*(1+.5*np.sin(np.arctan2(y,x)*2+a*5))
    V=np.stack([Rr*np.cos(F),Rr*np.sin(F),Z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(nz),np.arange(nf),indexing='ij'); k=(j+1)%nf; C=np.stack([i*nf+j,i*nf+k,(i+1)*nf+k,(i+1)*nf+j],-1).reshape(-1,4)
    M,a=material('Barro'); me=bpy.data.meshes.new('Vasija'); me.from_pydata(V.tolist(),[],C.tolist()); me.materials.append(M); me.shade_smooth(); va=bpy.data.objects.new('Vasija',me); s.collection.objects.link(va)
    p=a.obj('Object'); x,y,zz=a.xyz(p); fi=a.m('ARCTAN2',y,x); D=os.path.join(os.path.dirname(REC),'lib','bloque_c_img'); cre=None; zona=None
    for A,h,inc,la,an_,ho,im in HUE:
        I=bpy.data.images.load(f'{D}/huella_{im}.png',check_existing=True); I.colorspace_settings.name='Non-Color'; du=(fi-A)*radio(h); dv=zz-h; u=(du*math.cos(inc)+dv*math.sin(inc))/la+.5; v=(dv*math.cos(inc)-du*math.sin(inc))/la+.5
        t=a.img(I,a.vec(u,v,0),'EXTEND')-.5; d=a.vm('LENGTH',a.vec((u-.5)*1.28,(v-.5)*1.04,0),sal=1); zo=a.rango(d,.40,.56,1,0); cre=t*zo if cre is None else cre+t*zo; zona=zo if zona is None else zona+zo
    fino=a.ruido(p,900,6,.7); med=a.ruido(p,120,5,.6); estr=a.ruido(a.vec(fi*3,zz*900,0),1,4,.65); gra=a.voro(p,520,'F1'); grano=a.rango(gra,.0,.22,1,0)*a.rango(a.ruido(p,200,2),.52,.62); lib=1-zona*.92
    hum=a.rango(a.ruido(a.vec(fi*2.2,zz*42,0),1,5,.62),.38,.64); bar=a.rango(a.ruido(a.vec(fi*1.6,zz*130,3),1,5,.7),.52,.66)*lib   # barbotina que dejo la mano al subir
    a.pon(Base_Color=a.mix(cre*.34+.5,a.mix(hum,(.250,.155,.100),(.145,.086,.055)),a.mix(bar,(.29,.180,.115),(.40,.27,.18))),Roughness=a.rango(hum,0,1,.56,.30)+fino*.10-bar*.05,Coat_Weight=a.rango(hum,.2,1,.02,.30),Coat_Roughness=.16,Specular_IOR_Level=.5)
    n0=a.bump(estr*lib*.55+med*.5+bar*.45,.00055,.75); n1=a.bump(cre,.00105,1.0,n0); a.pon(Normal=a.bump(fino*.6+grano*.9*lib,.00012,.7,n1))
    # torno, agua y taller en sombra
    pl=mat('Plato',(.07,.05,.04),.35,.0); bpy.ops.mesh.primitive_cylinder_add(radius=.17,depth=.02,vertices=128,location=(0,0,-.010)); poner(bpy.context.object,pl)
    caja((4,.05,2),(0,1.6,.6),mat('Pared',(.06,.045,.035),.95),0); modelo('wooden_bucket_01','1k',(-.42,.75,-.12),(0,0,.4)); modelo('ceramic_vase_01','1k',(.34,.62,-.05),(0,0,0))
    gi=math.radians(-90)
    for c in range(1,n+1): va.rotation_euler=(0,0,gi+.02-.0052*(c-n*.5)); va.keyframe_insert('rotation_euler',frame=c)
    luz('AREA',(-.250,-.300,.255),1.7,(.008,-.07,.10),.026,(1.0,.77,.52)); luz('AREA',(.40,.12,.22),1.0,(0,0,.1),.35,(.45,.62,1.0)); luz('AREA',(-.5,1.2,.9),6,(0,1.5,.3),.4,(1,.62,.34)); cielo('lythwood_room',.030,visible=False)
    polvo(250,(0,-.05,.12),(.4,.3,.2),.00014,(.004,.003,.004),(1,.9,.75))
    f0=(.004,-radio(.10)+.0025,.100); c=camara((.055,-.325,.135),f0,90,foco=f0,f=7.1); recorrido(c,[(1,(.045,-.335,.130),(.006,-.07,.099)),(n,(.020,-.305,.122),(.002,-.07,.100))],.0008)
