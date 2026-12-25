"""Cada entidad. Tres patrones con el mismo centro y el mismo acercamiento: hoja, nautilo, tronco. Cada corte conserva el eje;
los anillos del tronco riman con la huella de P21. Cortes en los cuadros 47 y 91 (alineados con el paso 2)."""
from bloque_c import *
from nucleo import *
CORTES=(47,91); AJUSTES=dict(muestras=28,paso=2,cortes=CORTES)
IMG=os.path.join(os.path.dirname(REC),'lib','bloque_c_img')
def disco(rad,nr,na,fz,m,uv=True):
    V=[(0,0,fz(0,0))]; U=[(.5,.5)]
    for i in range(1,nr+1):
        for j in range(na): t=2*math.pi*j/na; r=i/nr; V.append((rad*r*math.cos(t),rad*r*math.sin(t),fz(r,t))); U.append((.5+.5*r*math.cos(t),.5+.5*r*math.sin(t)))
    C=[(0,1+j,1+(j+1)%na) for j in range(na)]+[(1+(i-1)*na+j,1+i*na+j,1+i*na+(j+1)%na,1+(i-1)*na+(j+1)%na) for i in range(1,nr) for j in range(na)]
    o=malla('Disco',V,C,m,True); u=o.data.uv_layers.new(name='UV'); u.data.foreach_set('uv',[c for l in o.data.loops for c in U[l.vertex_index]]); return o
def hoja_():
    M,a=material('Limbo'); I=bpy.data.images.load(IMG+'/nervadura.jpg'); I.colorspace_settings.name='Non-Color'; uv=a.obj('UV'); p=a.obj('Object'); t=a.nodo('ShaderNodeSeparateColor',{0:a.img(I,uv)}); gr,fi=E(a,t.outputs[0]),E(a,t.outputs[1])
    q=a.vm('ADD',p,a.vm('SCALE',a.ruido(p,260,3,color=True),.0016)); v1=a.rango(a.voro(q,560,'DISTANCE_TO_EDGE',dim='2D'),.0,.085,1,0); v2=a.rango(a.voro(q,1500,'DISTANCE_TO_EDGE',dim='2D'),.0,.10,1,0); ner=a.m('MAXIMUM',a.m('MAXIMUM',gr*1.0,fi*.85),a.m('MAXIMUM',v1*.52,v2*.26)); man=a.ruido(p,55,5,.65); cel=a.ruido(p,3800,3,.6)
    limbo=a.mix(a.rango(man,.35,.68),(.085,.19,.012),(.27,.27,.018)); cen=a.rango(a.vm('LENGTH',p,sal=1),.0,.030,.55,0); limbo=a.mix(cen,limbo,(.46,.36,.05)); limbo=a.mix(cel*.45,limbo,(.10,.17,.012)); c=a.mix(ner,limbo,(.90,.74,.26)); h=ner*-1+cel*.12
    nb=a.bump(h,.00035,.9); a.pon(Base_Color=a.mix(.35,c,(.05,.09,.02)),Roughness=.36,Normal=nb,Specular_IOR_Level=.4); tr=a.nodo('ShaderNodeBsdfTranslucent',{'Color':c,'Normal':nb}); ms=a.nodo('ShaderNodeMixShader',{0:.74}); a.N.links.new(a.b.outputs[0],ms.inputs[1]); a.N.links.new(tr.outputs[0],ms.inputs[2]); a.sale(ms)
    o=disco(.075,60,240,lambda r,t:.0075*r**1.6+.0030*r*r*math.sin(3*t+.6)+.0016*r*math.sin(9*t*.5),M); O=[o]
    W=mat('Rocio',(1,1,1),.0,trans=1,ior=1.333); rnd=random.Random(21)   # rocio
    for k in range(30):
        ang=rnd.random()*6.28; d=.006+.030*rnd.random()**.7; r=.0005+.0019*rnd.random()**2.6; bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=32,ring_count=16); g=bpy.context.object; g.data.shade_smooth(); q=d/.075; z=.0075*q**1.6+.0030*q*q*math.sin(3*ang+.6)+.0016*q*math.sin(4.5*ang); g.scale=(1+.1*rnd.random(),1,.62); g.location=(d*math.cos(ang),d*math.sin(ang),z+r*.30); poner(g,W); g.visible_shadow=False; O.append(g)
    neg=mat('Sombra',(.02,.03,.01),.9)   # otra hoja detras: su sombra blanda se adivina a traves del limbo y se mece
    for k,(x,y,rr,g0) in enumerate(((-.034,-.014,.022,.5),(.043,.012,.016,2.3))):
        V=[(rr*(1.5*math.cos(t)),rr*.62*math.sin(t)*(1-.35*math.cos(t)),0) for t in [2*math.pi*j/48 for j in range(48)]]; h=malla('Otra',V,[tuple(range(48))],neg); h.location=(x,y,-.030)
        for f in range(1,CORTES[0]+1): h.rotation_euler=(0,0,g0+.05*math.sin(f*.06+k)); h.location.x=x+.0015*math.sin(f*.05+k*2); h.keyframe_insert('rotation_euler',frame=f); h.keyframe_insert('location',frame=f)
        O.append(h)
    L=[luz('SPOT',(.10,.16,-.42),13,(-.004,.003,0),.012,(1.0,.80,.50),angulo=math.radians(9),mezcla=1.0),luz('SPOT',(-.30,.30,-.50),7,(-.034,.018,0),.02,(1.0,.72,.36),angulo=math.radians(9),mezcla=1.0),luz('AREA',(-.14,.12,.13),.10,(0,0,0),.10,(.55,.72,1.0)),luz('AREA',(.05,.16,.03),.16,(0,0,0),.05,(1,.85,.6))]; return O+L
def nautilo_():
    b=math.log(3.05)/(2*math.pi); RM=.082; T1=0; T0=-2*math.pi*3.35; ro=lambda t:RM*math.exp(b*t)
    M,a=material('Nacar'); p=a.obj('Object'); r=a.ruido(p,60,5,.6); fin=a.ruido(p,700,4,.6); ang=a.m('ARCTAN2',a.xyz(p)[1],a.xyz(p)[0]); cre=a.atrib('t'); est=a.ruido(a.vec(cre*46,0,0),1,3,.7)
    col=a.mix(a.rango(r,.35,.7),(.80,.70,.58),(.60,.42,.28)); nb=a.bump(fin*.5+est*.8,.00025,.5); a.pon(Base_Color=col,Roughness=a.rango(r,.3,.7,.14,.32),Thin_Film_Thickness=a.rango(r+est*.25,.3,.95,250,560,'LINEAR'),Thin_Film_IOR=1.45,Specular_IOR_Level=.75,Coat_Weight=.25,Coat_Roughness=.1,Normal=nb)
    tr=a.nodo('ShaderNodeBsdfTranslucent',{'Color':a.mix(.5,col,(1.0,.60,.30),'MULTIPLY')}); ms=a.nodo('ShaderNodeMixShader',{0:.26}); a.N.links.new(a.b.outputs[0],ms.inputs[1]); a.N.links.new(tr.outputs[0],ms.inputs[2]); a.sale(ms)
    def tubo(t): e=ro(t); i=ro(t-2*math.pi); return (e+i)/2,(e-i)/2,(e-i)/2*1.05
    V=[];C=[];At=[]; nt,nf=900,30
    for k in range(nt+1):
        t=T0+(T1-T0)*k/nt; c,rx,rz=tubo(t); w=1+.006*noise.noise(Vector((t*3,0,0)))
        for j in range(nf+1): f=math.pi*j/nf; q=c+rx*1.004*math.cos(f)*w; V.append((q*math.cos(t),q*math.sin(t),-rz*math.sin(f)**.86)); At.append(t)
    for k in range(nt):
        for j in range(nf): q=k*(nf+1)+j; C.append((q,q+1,q+nf+2,q+nf+1))
    o=malla('Concha',V,C,M,True); x=o.data.attributes.new('t','FLOAT','POINT'); x.data.foreach_set('value',np.asarray(At,np.float32)); m=o.modifiers.new('S','SOLIDIFY'); m.thickness=.00085; m.offset=0; O=[o]
    V=[];C=[];At=[]; k=0; t=T1-1.75; ns,nv=22,14   # tabiques: cada camara, la misma curva a otra escala
    while t>T0+.3:
        c,rx,rz=tubo(t); b0=len(V); tw=.03*noise.noise(Vector((k*.7,2,0)))
        for iv in range(nv+1):
            f=(math.pi/2)*iv/nv
            for iu in range(ns+1):
                u=iu/ns*2-1; hx=u; d=math.sqrt(max(0,1-u*u)); z=-math.sin(f)*d; dt=-.36*(1-(u*u*.9+(z*z)))-.10*u*(1-abs(u)); q=c+rx*hx; T=t+tw+dt; V.append((q*math.cos(T),q*math.sin(T),z*rz)); At.append(t)
        for iv in range(nv):
            for iu in range(ns): q=b0+iv*(ns+1)+iu; C.append((q,q+1,q+ns+2,q+ns+1))
        t-=.335*(1+.05*noise.noise(Vector((k*1.3,5,0)))); k+=1
    o=malla('Tabiques',V,C,M,True); x=o.data.attributes.new('t','FLOAT','POINT'); x.data.foreach_set('value',np.asarray(At,np.float32)); m=o.modifiers.new('S','SOLIDIFY'); m.thickness=.00055; m.offset=0; O.append(o)
    f=plano(1.2,(0,0,-.095),mat('Terciopelo',(.0025,.002,.002),1.0)); O.append(f)
    L=[luz('AREA',(-.20,.13,.055),1.5,(0,0,-.01),.035,(1.0,.76,.48)),luz('AREA',(.10,-.05,-.085),.42,(0,0,0),.05,(1.0,.58,.26)),luz('AREA',(.22,-.16,.20),.34,(0,0,0),.10,(.50,.68,1.0))]; return O+L
def tronco_():
    M,a=material('Tronco'); p=a.obj('Object'); x,y,_=a.xyz(p); r=a.vm('LENGTH',a.vec(x,y,0),sal=1); an=a.m('ARCTAN2',y,x); de=a.vm('NORMALIZE',a.vec(x,y,0))
    on=(a.ruido(a.vm('ADD',a.vm('SCALE',de,.75),a.vec(0,0,r*9)),1,3,.55)-.5)*.0085+(a.ruido(p,28,3)-.5)*.0024+(a.ruido(p,150,3)-.5)*.0009; rr=r*(1+(a.ruido(a.vm('SCALE',de,.8),1,2)-.5)*.22)+on*a.rango(r,0,.02)
    lento=a.ruido(a.vec(rr*70,0,0),1,4,.75); an_=(rr+(lento-.5)*.0085)*760; fa=a.m('FRACT',an_); an_i=a.m('FLOOR',an_); inten=E(a,a.nodo('ShaderNodeTexWhiteNoise',{'W':an_i},noise_dimensions='1D').outputs[0])
    tar=a.m('POWER',a.rango(fa,.10,.93),1.35)*a.rango(fa,.94,1,1,0); tar=tar*(inten*.5+.5); ra=a.ruido(a.vec(an*95,r*26,0),1,3,.7); rad=a.rango(ra,.58,.74)
    gri=a.voro(a.vec(an*2.1,r*5,0),1,'DISTANCE_TO_EDGE',dim='2D'); fib=a.ruido(p,2600,4,.7); poro=a.rango(a.voro(p,1700,'F1',dim='2D'),.10,.26,1,0)*(1-tar)
    # grietas radiales de secado: cunas que se abren hacia afuera
    G=None
    for ang,r0,w in((.72,.004,.028),(2.55,.012,.018),(4.05,.003,.022),(5.35,.020,.016),(3.3,.026,.012)):
        d=a.m('ABSOLUTE',a.m('SUBTRACT',a.m('WRAP',an-ang+(a.ruido(a.vec(r*70,ang,0),1,4)-.5)*.16,math.pi,-math.pi),0)); g=a.rango(d-a.rango(r,r0,r0+.055,0,w*1.0,'LINEAR'),-.004,.004,1,0)*a.rango(r,r0,r0+.004); G=g if G is None else a.m('MAXIMUM',G,g)
    alb=a.rango(r+on,.030,.050); cl=a.mix(alb,(.40,.18,.062),(.66,.40,.17)); os=a.mix(alb,(.035,.011,.004),(.105,.040,.012)); c=a.mix(tar,cl,os); c=a.mix(rad*.28,c,(.80,.55,.29)); c=a.mix(a.ruido(p,40,5,.65)*.35,c,(.20,.095,.04)); c=a.mix(a.rango(r,.0008,.0022,.85,0),c,(.09,.035,.014)); c=a.mix(poro*.45,c,(.12,.05,.02)); c=a.mix(G,c,(.008,.004,.002))
    sie=a.m('SINE',(x*.8+y*.6+(a.ruido(p,9,2)-.5)*.01)*2600); a.pon(Base_Color=c,Roughness=.62-tar*.18+fib*.12,Normal=a.bump(tar*.35+fib*.5-poro*.5-G*7+sie*.10+rad*.2,.00026,.9),Coat_Weight=.10,Coat_Roughness=.35)
    o=disco(.13,40,200,lambda r,t:.0006*math.sin(t*2+1)*r,M); L=[luz('SPOT',(-.40,.22,.090),13,(-.004,.002,0),.014,(1.0,.72,.42),angulo=math.radians(13),mezcla=1.0),luz('AREA',(.24,-.05,.16),.28,(0,0,0),.12,(.48,.66,1.0))]; return [o]+L
def construir(s,n):
    G=[hoja_(),nautilo_(),tronco_()]; cielo('lythwood_room',.05,visible=False); w=s.world
    def quien(f):
        k=0 if f<CORTES[0] else (1 if f<CORTES[1] else 2)
        for i,g in enumerate(G):
            for o in g: o.hide_render=i!=k
    cada_cuadro(quien); E0,E1=CORTES; c=camara((0,-.05,.2),(0,0,0),85,foco=.2,f=5.6); prev=None
    # mismo centro en los tres; el giro y el acercamiento continuan a traves de cada corte
    for i,(a,b,d0,d1,g0,el,ff) in enumerate(((1,E0-1,.150,.126,0,62,4.0),(E0,E1-1,.330,.288,.10,66,8.0),(E1,n,.215,.185,.20,64,5.6))):
        for f in range(a,b+1):
            t=(f-a)/(b-a); d=d0+(d1-d0)*t; az=math.radians(-90)+g0+.10*t; e=math.radians(el); m=Vector((0,0,0)) if i!=1 else Vector((0,0,-.004)); l=m+Vector((math.cos(e)*math.cos(az),math.cos(e)*math.sin(az),math.sin(e)))*d; q=(m-l).to_track_quat('-Z','Y'); q=q@Quaternion((0,0,1),.05*t+.05*i)
            if prev: q.make_compatible(prev)
            prev=q.copy(); c.location=l; c.rotation_quaternion=q; c.data.dof.focus_distance=d-(.002 if i!=1 else .0); c.data.dof.aperture_fstop=ff
            for r in('location','rotation_quaternion'): c.keyframe_insert(r,frame=f)
            c.data.dof.keyframe_insert('focus_distance',frame=f); c.data.dof.keyframe_insert('aperture_fstop',frame=f)
