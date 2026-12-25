from bodegon import *
from bloquef import _ruido,_rango,_op,_color
import busto as B
# «Si trato de encontrarme mirando solo mis piezas: soy mi ADN, mi oreja, mi mandibula, mi cabeza».
# Taller a oscuras: un haz recorre la mesa y va nombrando pedazos. Ve cada uno; nunca ve la obra.
AJUSTES=dict(muestras=40,paso=3)
def acostar(o,x,y,inclina=42,gira=0,z=0,extra=0):
    """Apoya un fragmento en la mesa con la cara exterior hacia la camara y hacia arriba."""
    e=Vector(o['afuera']); yaw=math.atan2(e.x,-e.y); R=Matrix.Rotation(math.radians(extra),3,'Z')@Matrix.Rotation(-math.radians(inclina),3,'X')@Matrix.Rotation(math.radians(gira),3,'Y')@Matrix.Rotation(-yaw,3,'Z')
    dg=bpy.context.evaluated_depsgraph_get(); m=o.evaluated_get(dg).to_mesh(); q=[R@v.co for v in m.vertices]; b=min(v.z for v in q); o.parent=None; o.rotation_mode='QUATERNION'; o.rotation_quaternion=R.to_quaternion(); o.location=(x,y,z-b-.0015)
def construir(s,n):
    P,F=B.fragmentos(24,4,.013); bpy.data.objects.remove(P)
    mesa=pbr('wood_table_worn','2k',1.3,1.4,tinte=(.42,.40,.38),rug=.95); N=mesa.node_tree; bs=N.nodes['Principled BSDF']; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; r=_ruido(N,tc,9,6,.68); r2=_ruido(N,tc,240,3,.75)
    pol=_op(N,'MULTIPLY',_rango(N,r,.44,.66,0,1),_rango(N,r2,.36,.62,.25,1)); N.links.new(_color(N,bs.inputs['Base Color'].links[0].from_socket,(.62,.60,.56),_op(N,'MULTIPLY',pol,.55)),bs.inputs['Base Color'])   # polvo de marmol
    plano(3.2,(0,.25,0),mesa,1,1.5)
    # la fila que el haz nombra: oreja (22), mandibula (16), cabeza (4)
    for k,x,y,inc,gi,ex in((20,-.60,.03,58,12,-10),(10,-.415,.07,50,-20,14),(13,-.255,-.015,62,35,20),(22,-.045,.0,38,4,-6),(16,.145,.005,34,-8,8),(4,.345,.015,40,10,-8)): acostar(F[k],x,y,inc,gi,0,ex)
    # segunda fila y fondo, casi en sombra
    for k,x,y,inc,gi,ex in((19,-.33,.26,35,0,30),(3,-.12,.25,40,80,-20),(0,.07,.30,30,-15,10),(14,.255,.24,45,20,-25),(6,.45,.23,40,0,15),(1,-.50,.24,30,10,0),(18,.02,.155,60,30,40),(12,-.165,.12,50,-30,10),(23,.245,.125,55,20,-15),(8,.055,-.115,70,50,30),(15,-.31,-.125,70,10,20)): acostar(F[k],x,y,inc,gi,0,ex)
    F[7].rotation_mode='XYZ'; acostar(F[7],-.22,.52,0,0,0,25); acostar(F[9],.30,.56,0,0,0,-30)
    for k in(2,5,11,17,21): bpy.data.objects.remove(F[k])
    ma=B.roca((.60,.585,.56)); migas(ma,(-.1,-.03,0),150,4,.38); migas(ma,(.20,.02,0),110,9,.24)
    modelo('wooden_hammer_01','2k',(-.72,.20,.03),(0,0,.5)); modelo('flathead_screwdriver','2k',(.17,-.16,.012),(0,0,1.9))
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
    c=camara((-.42,-.78,.30),(-.42,.0,.05),70,foco=(-.42,-.02,.05),f=2.6)
    recorrido(c,[(1,(-.56,-.80,.33),(-.50,.02,.055)),(118,(-.36,-.76,.30),(-.30,.01,.052)),(196,(-.13,-.72,.27),(-.02,.0,.052)),(n,(.16,-.66,.245),(.285,.0,.050))],.0015)
