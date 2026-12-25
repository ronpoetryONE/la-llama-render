from bodegon import *
from bloquef import _ruido,_rango,_op,_color
import busto as B
# «Si trato de encontrarme mirando solo mis piezas: soy mi ADN, mi oreja, mi mandibula, mi cabeza».
# Taller a oscuras: un haz recorre la mesa y va nombrando pedazos. Ve cada uno; nunca ve la obra.
AJUSTES=dict(muestras=40,paso=3)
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
def construir(s,n):
    P,F=B.fragmentos(24,4,.013); bpy.data.objects.remove(P)
    mesa=pbr('wood_table_worn','2k',1.3,1.4,tinte=(.42,.40,.38),rug=.95); N=mesa.node_tree; bs=N.nodes['Principled BSDF']; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; r=_ruido(N,tc,9,6,.68); r2=_ruido(N,tc,240,3,.75)
    pol=_op(N,'MULTIPLY',_rango(N,r,.44,.66,0,1),_rango(N,r2,.36,.62,.25,1)); N.links.new(_color(N,bs.inputs['Base Color'].links[0].from_socket,(.62,.60,.56),_op(N,'MULTIPLY',pol,.55)),bs.inputs['Base Color'])   # polvo de marmol
    plano(3.2,(0,.25,0),mesa,1,1.5)
    # la fila que el haz nombra: oreja (22), mandibula (15), cabeza (4)
    for k,x,y,inc,gi,ex in((19,-.60,.03,58,12,-10),(10,-.415,.07,50,-20,14),(13,-.255,-.015,62,35,20),(22,-.045,.0,38,4,-6),(15,.145,.005,34,-8,8),(4,.345,.015,40,10,-8)): acostar(F[k],x,y,inc,gi,0,ex)
    # segunda fila y fondo, casi en sombra
    for k,x,y,inc,gi,ex in((18,-.33,.26,35,0,30),(3,-.12,.25,40,80,-20),(0,.07,.30,30,-15,10),(14,.255,.24,45,20,-25),(6,.45,.23,40,0,15),(1,-.50,.24,30,10,0),(17,.02,.155,60,30,40),(12,-.165,.12,50,-30,10),(21,.245,.135,55,20,-15),(8,.055,-.115,70,50,30)): acostar(F[k],x,y,inc,gi,0,ex)
    F[7].rotation_mode='XYZ'; acostar(F[7],-.22,.52,0,0,0,25); acostar(F[9],.30,.56,0,0,0,-30)
    for k in(2,5,11,16,20): bpy.data.objects.remove(F[k])
    ma=B.roca((.60,.585,.56)); migas(ma,(-.1,-.03,0),150,4,.38); migas(ma,(.20,.02,0),110,9,.24)
    modelo('wooden_hammer_01','2k',(-.72,.20,.03),(0,0,.5))
    # un solo haz calido, con polvo, desde atras; el resto es noche verde
    L=luz('SPOT',(0,.62,.78),62,(0,0,0),.035,(1,.74,.46),angulo=math.radians(21),mezcla=.55)
    pos=[(1,-.80),(60,-.60),(118,-.36),(168,-.20),(206,-.045),(226,.145),(247,.345),(n,.36)]
    def en(f):
        k=0
        while k<len(pos)-2 and f>pos[k+1][0]: k+=1
        a,b=pos[k],pos[k+1]; return a[1]+(b[1]-a[1])*suave((f-a[0])/(b[0]-a[0]))
    xs=[en(f) for f in range(1,n+1)]; xs=[sum(xs[max(0,i-9):i+10])/len(xs[max(0,i-9):i+10]) for i in range(n)]
    for f in range(1,n+1):
        x=xs[f-1]; a=Vector((x-.16+.10*math.sin(f*.01),.60,.76)); L.location=a; L.rotation_euler=(Vector((x,.0,.045))-a).to_track_quat('-Z','Y').to_euler(); L.keyframe_insert('location',frame=f); L.keyframe_insert('rotation_euler',frame=f)
    luz('AREA',(1.2,.9,.8),2.6,(0,.1,.05),.8,(.34,.72,.60)); luz('AREA',(-.3,-1.3,.9),.55,(0,.0,.0),.7,(.60,.85,.80))
    niebla((3.2,2.2,1.4),(0,.2,.70),.10,.35,(1,.97,.9)); polvo(260,(-.1,.15,.22),(1.5,.8,.44),.0005,(.02,-.01,.008),(1,.92,.8))
    c=camara((-.42,-.70,.46),(-.42,.0,.04),70,foco=(-.42,-.01,.045),f=2.8)
    recorrido(c,[(1,(-.56,-.70,.50),(-.50,.03,.035)),(118,(-.36,-.67,.46),(-.30,.02,.035)),(196,(-.13,-.63,.42),(-.02,.01,.038)),(n,(.17,-.56,.39),(.30,.005,.036))],.0015)
