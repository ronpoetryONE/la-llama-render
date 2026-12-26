from bodegon import *
from bloquef import _ruido,_rango,_op,_color
import busto as B
# «Si trato de encontrarme mirando solo mis piezas: soy mi ADN, mi oreja, mi mandibula, mi cabeza».
# Taller a oscuras: un haz recorre la mesa y va nombrando pedazos. Ve cada uno; nunca ve la obra.
AJUSTES=dict(muestras=24,paso=3)
SONIDOS=[]     # solo se mueve la luz
def _casco(P):
    P=sorted(set(map(tuple,np.round(P,5)))); 
    if len(P)<3: return P
    def m(L):
        h=[]
        for p in L:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h[:-1]
    return m(P)+m(P[::-1])
def acostar(o,x,y,inclina=42,gira=0,z=0,extra=0):
    """Deja caer el fragmento desde una pose: rueda sobre su apoyo hasta que el centro de masa queda dentro de la base. Reposo real, no equilibrismo."""
    e=Vector(o['afuera']); yaw=math.atan2(e.x,-e.y); R=np.array(Matrix.Rotation(-math.radians(inclina),3,'X')@Matrix.Rotation(math.radians(gira),3,'Y')@Matrix.Rotation(-yaw,3,'Z'))
    dg=bpy.context.evaluated_depsgraph_get(); m=o.evaluated_get(dg).to_mesh(); V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); cm=V.mean(0); V=V-cm
    for it in range(900):
        W=V@R.T; b=W[:,2].min(); T=W[W[:,2]<b+.0011][:,:2]; H=np.array(_casco(T)); k=len(H); mejor=None; dentro=k>2
        for i in range(k):
            p,q=H[i],H[(i+1)%k]; d=q-p; L=(d@d); u=0 if L<1e-12 else np.clip(-(p@d)/L,0,1); c=p+u*d; D=np.hypot(*c)
            if d[0]*(-p[1])-d[1]*(-p[0])<0: dentro=False
            if mejor is None or D<mejor[0]: mejor=(D,c)
        if dentro or mejor[0]<.0008: break
        d=-mejor[1]/mejor[0]; eje=Vector((-d[1],d[0],0)); R=np.array(Matrix.Rotation(math.radians(.35),3,eje))@R
    R=np.array(Matrix.Rotation(math.radians(extra),3,'Z'))@R; b=(V@R.T)[:,2].min(); M=Matrix(R.tolist()); o.parent=None; o.rotation_mode='QUATERNION'; o.rotation_quaternion=M.to_quaternion(); o.location=Vector((x,y,z-b-.0006))-M@Vector(cm)
def montar(o,x,y,alto,inclina,gira,extra,madera,laton):
    """Fragmento de estudio sobre peana: cubo de madera y varilla de laton que entra por detras, como en una gliptoteca."""
    e=Vector(o['afuera']); yaw=math.atan2(e.x,-e.y); M=Matrix.Rotation(math.radians(extra),3,'Z')@Matrix.Rotation(-math.radians(inclina),3,'X')@Matrix.Rotation(math.radians(gira),3,'Y')@Matrix.Rotation(-yaw,3,'Z'); o.parent=None; o.rotation_mode='QUATERNION'; o.rotation_quaternion=M.to_quaternion(); o.location=(x,y,alto)
    e=M@e; q=Vector((x,y,alto))-Vector((e.x,e.y,0)).normalized()*.020
    b=caja((.075,.075,.026),(q.x,q.y,.0131),madera,.0025); b.rotation_euler=(0,0,math.radians(extra*1.5+4)); r=torno('Varilla',[(0,alto-.026),(.0024,alto-.026),(.0024,.004),(.0060,.0035),(.0066,.0005),(.0066,0)],laton,24); r.location=(q.x,q.y,.026)
def mate(M,mas=.13):
    """Marmol de taller, sin encerar: sin capa y algo mas aspero, para que no parezca porcelana."""
    N=M.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=0; r=b.inputs['Roughness']
    if r.links: N.links.new(_op(N,'ADD',_op(N,'MULTIPLY',r.links[0].from_socket,.9),mas),r)
def torso(x,y,giro):
    """El pecho del busto con el cuello roto: lo primero que se ve, y se entiende al instante que falta la cabeza."""
    v=B._semillas; B._semillas=lambda n,q:[Vector((0,0,.12)),Vector((0,0,.36))]; P,G=B.fragmentos(2,4,.022); B._semillas=v; a,b=sorted(G,key=lambda o:o['casa'][2]); bpy.data.objects.remove(b); a.parent=None; bpy.data.objects.remove(P)
    c=Vector(a['casa']); a.rotation_euler=(0,0,giro); a.location=Vector((x,y,0))+Matrix.Rotation(giro,3,'Z')@c; return a
def fluido(cam,K_,s_=13):
    """Un travelin que pasa por varias posiciones sin detenerse en ninguna: tramos rectos alisados."""
    n=bpy.context.scene.frame_end; fs=[k[0] for k in K_]; X=np.array([list(k[1])+list(k[2])+[k[3]] for k in K_],float); xs=np.arange(-60,n+61)
    def ex(q):
        i=max(0,min(len(fs)-2,int(np.searchsorted(fs,q))-1)); u=(q-fs[i])/(fs[i+1]-fs[i]); return X[i]+(X[i+1]-X[i])*u
    Y=np.array([ex(q) for q in xs]); w=np.exp(-.5*(np.arange(-40,41)/s_)**2); w/=w.sum(); Z=np.array([(Y[f+60-40:f+60+41]*w[:,None]).sum(0) for f in range(1,n+1)]); an=None
    for f in range(1,n+1):
        l,m=Vector(Z[f-1][:3]),Vector(Z[f-1][3:6]); q=(m-l).to_track_quat('-Z','Y')
        if an is not None: q.make_compatible(an)
        an=q.copy(); cam.location=l; cam.rotation_quaternion=q; cam.data.lens=Z[f-1][6]; cam.data.dof.focus_distance=(m-l).length-.01
        cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f); cam.data.keyframe_insert('lens',frame=f); cam.data.dof.keyframe_insert('focus_distance',frame=f)
# cuadro en que el haz llega a cada pieza, segun la voz: «mis piezas» (124), «ADN» (179), «oreja» (205), «mandibula» (228), «cabeza» (248)
HAZ=[(1,(-.60,.07,.17)),(56,(-.60,.07,.17)),(106,(-.375,-.01,.07)),(134,(-.34,-.01,.07)),(170,(-.205,.005,.110)),(184,(-.195,.005,.110)),(205,(-.040,.0,.095)),(228,(.150,.0,.092)),(248,(.350,.0,.092)),(255,(.355,.0,.092))]
def construir(s,n):
    P,F=B.fragmentos(24,4,.013); bpy.data.objects.remove(P); mate(B.marmol())
    mesa=pbr('wood_table_worn','2k',1.3,1.4,tinte=(.42,.40,.38),rug=1.1); N=mesa.node_tree; bs=N.nodes['Principled BSDF']; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; r=_ruido(N,tc,9,6,.68); r2=_ruido(N,tc,240,3,.75)
    pol=_op(N,'MULTIPLY',_rango(N,r,.44,.66,0,1),_rango(N,r2,.36,.62,.25,1)); N.links.new(_color(N,bs.inputs['Base Color'].links[0].from_socket,(.62,.60,.56),_op(N,'MULTIPLY',pol,.55)),bs.inputs['Base Color'])   # polvo de marmol
    plano(3.2,(0,.25,0),mesa,1,1.5)
    torso(-.60,.09,.30)
    # la fila que el haz nombra: rizos (3), oreja (22), mandibula (15), cabeza (4)
    F[22].modifiers['Cascara'].thickness=.004; F[15].modifiers['Cascara'].thickness=.008; F[4].modifiers['Cascara'].thickness=.008   # sin que el interior asome por la oreja o la nariz
    mad=pbr('wood_table_worn','2k',4,1.0,tinte=(.30,.25,.21),rug=.9); lat=metal('Varilla',(.72,.50,.22),.28,esc=20)
    for k,x,y,al,inc,gi,ex in((3,-.200,.010,.105,4,0,12),(22,-.045,.0,.105,10,4,-24),(15,.150,.005,.115,8,-6,-14),(4,.350,.010,.110,6,4,-22)): montar(F[k],x,y,al,inc,gi,ex,mad,lat)
    # caida junto al torso: la nuca con su pelo, que se reconoce
    acostar(F[19],-.385,-.005,40,12,0,-6)
    # segunda fila y fondo, en penumbra: mechones, mejilla, hombro
    for k,x,y,inc,gi,ex in((1,-.12,.27,40,80,-20),(0,.07,.32,30,-15,10),(14,.255,.24,45,20,-25),(6,.45,.23,40,0,15),(21,.245,.135,55,20,-15),(20,-.30,.22,30,0,20),(12,-.295,-.105,55,-30,10)): acostar(F[k],x,y,inc,gi,0,ex)
    F[7].rotation_mode='XYZ'; acostar(F[7],-.10,.60,0,0,0,25); acostar(F[9],.30,.56,0,0,0,-30)
    for k in(2,5,8,10,11,13,16,17,18): bpy.data.objects.remove(F[k])
    ma=B.roca((.60,.585,.56)); migas(ma,(-.36,-.03,0),170,4,.26); migas(ma,(.10,.02,0),130,9,.26)
    modelo('wooden_hammer_01','2k',(-.86,-.02,.03),(0,0,1.9))
    # un solo haz calido, con polvo, desde un costado y algo atras; ancho sobre el torso, estrecho sobre cada pieza
    L=luz('SPOT',(0,.62,.78),58,(0,0,0),.03,(1,.78,.52),angulo=math.radians(20),mezcla=.6)
    def en(f):
        k=0
        while k<len(HAZ)-2 and f>HAZ[k+1][0]: k+=1
        a,b=HAZ[k],HAZ[k+1]; return Vector(mezcla(a[1],b[1],suave((f-a[0])/(b[0]-a[0]))))
    xs=[en(f) for f in range(1,n+1)]; xs=[sum(xs[max(0,i-5):i+6],Vector())/len(xs[max(0,i-5):i+6]) for i in range(n)]
    for f in range(1,n+1):
        x=xs[f-1]; w=suave((x.x+.56)/.16); a=x+Vector((mezcla(-.80,-.655,w),mezcla(-.24,.095,w),mezcla(.62,.43,w))); a=a.lerp(x+Vector((-.24,-.50,.62)),math.exp(-((x.x+.36)/.085)**2)); L.location=a; L.rotation_euler=(x-a).to_track_quat('-Z','Y').to_euler(); L.keyframe_insert('location',frame=f); L.keyframe_insert('rotation_euler',frame=f)
        L.data.spot_size=math.radians(mezcla(25,20,w)); L.data.keyframe_insert('spot_size',frame=f); L.data.energy=mezcla(105,58,w)*(.45+.55*suave((f+8)/34)); L.data.keyframe_insert('energy',frame=f)
    # contraluz verde de la noche: dibuja el borde de todas las piezas, para que ninguna sea un bulto negro
    luz('AREA',(.5,1.25,.75),6.5,(-.15,.0,.08),1.3,(.34,.72,.60),tam_y=.5); luz('AREA',(-.3,-1.5,.9),1.5,(-.1,.0,.05),.9,(.60,.85,.80))
    niebla((3.2,2.2,1.4),(0,.2,.70),.07,.35,(1,.97,.9)); polvo(300,(-.2,.12,.24),(1.6,.8,.48),.0005,(.02,-.01,.008),(1,.92,.8))
    c=camara((-.30,-1.5,.36),(-.40,.0,.12),72,foco=(-.45,.02,.12),f=2.8)
    fluido(c,[(1,(-.31,-1.62,.40),(-.400,.02,.118),66),(60,(-.33,-1.46,.36),(-.410,.02,.112),67),(122,(-.31,-1.20,.30),(-.355,.0,.088),69),(176,(-.17,-.82,.225),(-.150,.0,.090),71),(206,(-.09,-.72,.205),(-.012,.0,.090),72),(230,(.06,-.67,.190),(.150,.0,.093),72),(n,(.20,-.63,.175),(.310,.0,.096),72)])
