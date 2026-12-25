from bodegon import *
from bloquef import _ruido,_rango,_op,_color
import busto as B
# «Si trato de encontrarme mirando solo mis piezas: soy mi ADN, mi oreja, mi mandibula, mi cabeza».
# Taller a oscuras: un haz recorre la mesa y va nombrando pedazos. Ve cada uno; nunca ve la obra.
AJUSTES=dict(muestras=26,paso=3)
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
def construir(s,n):
    P,F=B.fragmentos(24,4,.013); bpy.data.objects.remove(P)
    mesa=pbr('wood_table_worn','2k',1.3,1.4,tinte=(.42,.40,.38),rug=.95); N=mesa.node_tree; bs=N.nodes['Principled BSDF']; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; r=_ruido(N,tc,9,6,.68); r2=_ruido(N,tc,240,3,.75)
    pol=_op(N,'MULTIPLY',_rango(N,r,.44,.66,0,1),_rango(N,r2,.36,.62,.25,1)); N.links.new(_color(N,bs.inputs['Base Color'].links[0].from_socket,(.62,.60,.56),_op(N,'MULTIPLY',pol,.55)),bs.inputs['Base Color'])   # polvo de marmol
    plano(3.2,(0,.25,0),mesa,1,1.5)
    # la fila que el haz nombra: oreja (22), mandibula (15), cabeza (4)
    F[22].modifiers['Cascara'].thickness=.004; F[15].modifiers['Cascara'].thickness=.008; F[4].modifiers['Cascara'].thickness=.008   # sin que el interior asome por la oreja o la nariz
    mad=pbr('wood_table_worn','2k',4,1.0,tinte=(.55,.42,.32),rug=.8); lat=metal('Varilla',(.72,.50,.22),.28,esc=20)
    for k,x,y,al,inc,gi,ex in((22,-.045,.0,.105,10,4,-24),(15,.150,.005,.115,8,-6,-14),(4,.350,.010,.110,6,4,-22)): montar(F[k],x,y,al,inc,gi,ex,mad,lat)
    for k,x,y,inc,gi,ex in((19,-.60,.03,58,12,-10),(10,-.415,.05,50,-20,14),(13,-.235,-.025,62,35,20)): acostar(F[k],x,y,inc,gi,0,ex)
    # segunda fila y fondo, casi en sombra
    for k,x,y,inc,gi,ex in((18,-.33,.26,35,0,30),(3,-.12,.25,40,80,-20),(0,.07,.30,30,-15,10),(14,.255,.24,45,20,-25),(6,.45,.23,40,0,15),(1,-.50,.24,30,10,0),(17,.02,.155,60,30,40),(12,-.165,.12,50,-30,10),(21,.245,.135,55,20,-15),(8,.058,-.125,70,50,30)): acostar(F[k],x,y,inc,gi,0,ex)
    F[7].rotation_mode='XYZ'; acostar(F[7],-.22,.52,0,0,0,25); acostar(F[9],.30,.56,0,0,0,-30)
    for k in(2,5,11,16,20): bpy.data.objects.remove(F[k])
    ma=B.roca((.60,.585,.56)); migas(ma,(-.1,-.03,0),150,4,.38); migas(ma,(.20,.02,0),110,9,.24)
    modelo('wooden_hammer_01','2k',(-.72,.20,.03),(0,0,.5))
    # un solo haz calido, con polvo, desde atras; el resto es noche verde
    L=luz('SPOT',(0,.62,.78),58,(0,0,0),.03,(1,.78,.52),angulo=math.radians(19),mezcla=.6)
    pos=[(1,-.80),(60,-.60),(118,-.36),(168,-.20),(206,-.045),(226,.145),(247,.345),(n,.36)]
    def en(f):
        k=0
        while k<len(pos)-2 and f>pos[k+1][0]: k+=1
        a,b=pos[k],pos[k+1]; return a[1]+(b[1]-a[1])*suave((f-a[0])/(b[0]-a[0]))
    xs=[en(f) for f in range(1,n+1)]; xs=[sum(xs[max(0,i-9):i+10])/len(xs[max(0,i-9):i+10]) for i in range(n)]
    for f in range(1,n+1):
        x=xs[f-1]; a=Vector((x-.66,.10,.52)); L.location=a; L.rotation_euler=(Vector((x+.005,-.005,.080))-a).to_track_quat('-Z','Y').to_euler(); L.keyframe_insert('location',frame=f); L.keyframe_insert('rotation_euler',frame=f)
    luz('AREA',(1.2,.9,.8),2.6,(0,.1,.05),.8,(.34,.72,.60)); luz('AREA',(-.3,-1.3,.9),.55,(0,.0,.0),.7,(.60,.85,.80))
    niebla((3.2,2.2,1.4),(0,.2,.70),.10,.35,(1,.97,.9)); polvo(260,(-.1,.15,.22),(1.5,.8,.44),.0005,(.02,-.01,.008),(1,.92,.8))
    c=camara((-.42,-.74,.27),(-.42,.0,.07),72,foco=(-.42,-.03,.07),f=2.6)
    recorrido(c,[(1,(-.58,-.76,.33),(-.52,.02,.050)),(118,(-.36,-.74,.28),(-.30,.01,.058)),(196,(-.12,-.70,.21),(-.02,.0,.088)),(n,(.20,-.62,.175),(.300,.0,.096))],.0015)
