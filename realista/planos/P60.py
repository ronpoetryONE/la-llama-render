from nucleo import *
from origen import *
from halo import halo
from lago import _N
AJUSTES=dict(muestras=48,paso=3)
SONIDOS=[(1,'v2_llamas',.06,'largo'),(126,'bloom',.12)]
UNA=132          # «...que yo tambien la conozca»: la llama y el sol ya son una sola luz
def construir(s,n):
    # Rima con el primer plano: la misma llama en macro. Vamos dentro del bote; al retroceder, el sol nace exactamente detras de ella.
    AZ=0.; ALT=.0215
    alt=lambda f: mezcla(-.012,ALT,suave((f-1)/(UNA-1))**.9)
    k,c,bg=cielo_oro('industrial_sunset_02_puresky',.34,az=.55,res='8k',tinte=(.98,.76,.62),comprime=14.,alto_r=(.015,.20),sat=1.05,gama=1.25,tope=3.,alto=(.20,.36,.95))
    sol(k,c,alt,AZ,radio=.0100,fuerza=90,aura=16.0)
    for f in range(1,n+1): bg.inputs[1].default_value=mezcla(.13,.36,suave((f-10)/(UNA-5))); bg.inputs[1].keyframe_insert('default_value',frame=f)
    s.cycles.adaptive_threshold=.03; s.cycles.transparent_max_bounces=32
    agua(6000,onda=.010,escala=.55,vel=.28,color=(.006,.009,.014))
    v=lambda x:.22+.9*(1-math.exp(-(x/330)**2))
    cerro(2300,-2300,2300,185,2.2,620,forma=v,alto=120,cerca=(.060,.050,.068),lejos=(.17,.105,.075),oro=(.40,.16,.035),az=AZ,abre=.22)
    arboleda(620,-520,520,15,14,alto=20,cerca=(.020,.017,.022),lejos=(.10,.062,.045),oro=(.30,.11,.022),az=AZ,abre=.16)
    for y,h,a,se in((420,16,.55,3.1),(190,9,.45,5.2),(90,4.6,.36,7.7),(44,2.4,.30,1.4),(22,1.2,.24,9.3)): bruma_oro(y,y*2.4+16,h,a,se,color=(.62,.31,.11),sombra=(.075,.070,.095),az=AZ,vel=.12)
    # ---- el bote: proa hacia +Y, hacia el sol
    P=bote((0,0,0),rumbo=math.pi/2,farol=False,mece=.35)[0]; fondo_bote(P)
    mi=pbr('weathered_brown_planks','2k',1.6,1.0,tinte=(.70,.58,.47)); L=3.4; u0=.79
    def borda(u): w=.62*(math.sin(math.pi*min(1,.30+u*.70))**.72); return w,.27+.17*u**2.4+.05*(1-u)**2
    for j in range(5):      # cubierta de proa: cinco tablas que siguen la borda
        for lado in(0,):
            q0,q1=-1+2*j/5+.012,-1+2*(j+1)/5-.012; V=[];C=[]; m=14
            for i in range(m+1):
                u=u0+(.978-u0)*i/m; w,z=borda(u); w=max(.004,w-.010); V+=[((u-.5)*L,q0*w,z-.004),((u-.5)*L,q1*w,z-.004)]
            for i in range(m): C.append((2*i,2*i+2,2*i+3,2*i+1))
            o=malla('Cubierta',V,C,mi); so=o.modifiers.new('S','SOLIDIFY'); so.thickness=.018; so.offset=0; b=o.modifiers.new('B','BEVEL'); b.width=.0025; b.segments=2; o.parent=P
    xl=(.885-.5)*L; zb=borda(.885)[1]+.004
    G=bpy.data.objects.new('Taco',None); s.collection.objects.link(G); G.parent=P; G.location=(xl,0,zb); G.rotation_euler=(0,0,.07)      # peana de tablas clavadas donde se apoya el farol
    for q,z,t_ in((-.060,.0655,(.17,.056,.017)),(.0005,.066,(.176,.058,.018)),(.0610,.0652,(.168,.057,.017))): o=caja(t_,(0,q,z),mi,.003); o.rotation_euler=(0,.004*q/.06,.012*q/.06); o.parent=G
    for q in(-.062,.062): o=caja((.024,.170,.056),(q,0,.029),mi,.004); o.parent=G
    hi=mat('Clavo',(.05,.035,.028),.5,.9)
    for x in(-.062,.062):
        for y in(-.070,-.048,-.012,.014,.050,.072): bpy.ops.mesh.primitive_cylinder_add(radius=.0028,depth=.0016,vertices=16,location=(0,0,0)); o=bpy.context.object; o.data.materials.append(hi); o.parent=G; o.location=(x,y,.0752)
    # un cabo adujado en la cubierta
    cv=bpy.data.curves.new('Cabo','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.0058; cv.bevel_resolution=4; ca=mat('Canamo',(.30,.21,.12),.9); k3=_N(ca.node_tree); b3=ca.node_tree.nodes['Principled BSDF']; wv=k3.n('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=34; wv.inputs['Distortion'].default_value=1.5; k3.pon(wv.inputs['Vector'],k3.n('ShaderNodeTexCoord').outputs['Object']); bu=k3.n('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0015; k3.pon(bu.inputs['Height'],wv.outputs[1]); k3.pon(b3.inputs['Normal'],bu.outputs[0]); cv.materials.append(ca); sp=cv.splines.new('POLY'); m=260; sp.points.add(m)
    for i,p in enumerate(sp.points):
        t=i/m; a=t*6.283*4.6; r=.030+.013*t*4.6/1.05; p.co=(r*math.cos(a)*1.04,r*math.sin(a),.0060+.0022*math.sin(a*1.7),1)
        if t>.965: q=(t-.965)/.035; p.co=(p.co[0]+.10*q*q,p.co[1]-.05*q,p.co[2],1)
    o=bpy.data.objects.new('Cabo',cv); s.collection.objects.link(o); o.parent=P; o.location=(xl-.215,-.115,borda(.82)[1]+.006)
    FA,fl,l=lampara((xl,0,zb+.075),energia=2.6,rot=-math.pi/2+.22,semilla=2); FA.parent=P
    # un cabo enrollado y un remo descansan dentro: alguien viaja aqui
    so_=luz('SUN',(0,50,2),0,(0,0,0),.02,(1.,.50,.20)); so_.rotation_euler=(Vector((0,-1,-math.tan(.06)))).to_track_quat('-Z','Y').to_euler(); anima(so_.data,'energy',[(20,0),(UNA,7.0)]); so_.visible_glossy=False
    luz('AREA',(0,-2.8,2.6),7.0,(0,.6,.3),2.2,(.42,.58,1.0)).visible_glossy=False
    g=halo(.42,.75,.9,.5); I=g.inputs['Strength']
    for f in range(1,n+1): I.default_value=mezcla(.34,.80,suave((f-70)/(UNA-60))); I.keyframe_insert('default_value',frame=f)
    # ---- camara: siempre sobre la recta que une el sol con la llama desde que se encuentran
    cam=camara((0,-1,.5),(0,1,.5),45,foco=1.,f=2.4); pos={}
    for f in range(1,n+1): s.frame_set(f); pos[f]=(fl.matrix_world@Vector((0,0,.0135))).copy()
    s.frame_set(1)
    def fn(f):
        p=pos[f]; q=(f-1)/(n-1); d=mezcla(.43,3.02,(1-(1-q)**1.9)*suave(min(1,(f+26)/(UNA*1.05)))); j=1-suave((f-6)/(UNA-6))
        a=alt(f); lat=.105*j; h=.030*j; cp=p+Vector((lat,-d*math.cos(a),-d*math.sin(a)+h)); ang=math.radians(2.05); mz=mezcla(ang,.0,j)
        return cp,p+Vector((mezcla(0,.088,j),0,math.tan(mz)*d)),45,(cp-p).length
    camina(cam,fn)
