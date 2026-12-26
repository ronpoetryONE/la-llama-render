from nucleo import *
from espejo import *
from vapor import vapor
AJUSTES=dict(muestras=40,paso=2)
DESLIZA=1   # el cuadernillo ya viene deslizandose cuando entra el plano
SONIDOS=[(DESLIZA,'v2_pagina',.10,'largo')]
def papel(nombre,img=None,color=(.80,.74,.62)):
    M=mat(nombre,color,.62); N=M.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.35; R=Red(N)
    if img:
        t=R.nodo('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); uv=R.nodo('ShaderNodeUVMap'); R.une(uv.outputs[0],t.inputs[0]); R.une(t.outputs[0],b.inputs['Base Color'])
    tc=R.nodo('ShaderNodeTexCoord'); h=R.m('ADD',R.m('MULTIPLY',R.ruido(tc.outputs['Object'],900,3),.35),R.ruido(tc.outputs['Object'],28,3)); bu=R.nodo('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.0011; R.une(h,bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal']); return M
def cuadernillo():
    """Folleto cosido de 14 x 21,4 cm: tapa de cartulina algo levantada y paginas dentro."""
    A,B=.140,.214; P=bpy.data.objects.new('Cuadernillo',None); bpy.context.scene.collection.objects.link(P); rnd=random.Random(3); tapa=papel('Tapa',os.path.join(RAIZ,'lib','portada_expiacion.jpg')); hoja=papel('Hoja'); nx,ny=36,44
    capas=[('t',0)]+[('h',i) for i in range(9)]+[('c',0)]
    for j,(tipo,i) in enumerate(reversed(capas)):
        z=.0006+j*.00036; sup=j/(len(capas)-1); en=.0016 if tipo=='h' else 0; V=[];C=[];UV=[]; rx,rr=(rnd.random()-.5)*.0009,(rnd.random()-.5)*.002
        for b in range(ny+1):
            for a in range(nx+1):
                u,v=a/nx,b/ny; x=(u-.5)*(A-en)+ (rx if tipo=='h' else 0); y=(v-.5)*(B-en*1.6)
                lev=sup**1.5*(.0065*u**2.6*(1+.35*math.sin(v*4+.6))+.007*max(0,(u-.72)/.28)**2*max(0,(.28-v)/.28)**2) # esquina inferior que se abre
                lomo=-.0020*sup*max(0,1-u/.05)**2
                V.append((x+rr*v*u,y,z+lev+lomo+.0004*noise.noise(Vector((u*4,v*5,j*.4))))); UV.append((u,v))
        for b in range(ny):
            for a in range(nx): k=b*(nx+1)+a; C.append((k,k+1,k+nx+2,k+nx+1))
        o=malla('Pliego',V,C,tapa if tipo!='h' else hoja,True); ul=o.data.uv_layers.new(name='UVMap')
        for l in o.data.loops: ul.data[l.index].uv=UV[l.vertex_index]
        so=o.modifiers.new('S','SOLIDIFY'); so.thickness=.00026 if tipo!='h' else .00012; o.parent=P
    return P
def construir(s,n):
    # Dos tazas: alguien estuvo aqui y comparte un discurso. La sombra de las hojas se abre justo sobre el titulo.
    cielo('comfy_cafe',.62,giro=1.2,color=(1,.72,.45)); mm=pbr('wood_table_worn','2k',.95,1.1,tinte=(.95,.80,.66),rug=.95)
    caja((1.7,1.0,.035),(0,-.02,-.0175),mm,.009)
    # la ventana del cafe al fondo, por donde entra el sol: solo bokeh
    F=mat('Fondo',(0,0,0),1); N=F.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; g=R.nodo('ShaderNodeNewGeometry'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(g.outputs['Position'],sx.inputs[0]); nu=R.ruido(g.outputs['Position'],4.5,3); cr=R.nodo('ShaderNodeValToRGB'); R.une(R.rango(R.m('ADD',nu,R.m('MULTIPLY',sx.outputs[2],.12)),.26,.62,0,1,False),cr.inputs[0]); e=cr.color_ramp.elements; e[0].color=(.10,.075,.02,1); e[1].color=(2.6,1.55,.62,1); q=e.new(.5); q.color=(.62,.36,.10,1); R.une(cr.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1
    q=malla('Fondo',[(-2.6,0,-1.6),(2.6,0,-1.6),(2.6,0,1.6),(-2.6,0,1.6)],[(0,1,2,3)],F); q.location=(0,3.0,0); q.visible_diffuse=False; osc=mat('Montante',(.035,.022,.014),.6)
    for x,w in((-1.75,.10),(-.92,.06),(-.12,.10),(.70,.06),(1.35,.62)): caja((w,.08,3.4),(x,2.85,.0),osc,.01)
    caja((5.4,.12,.07),(0,2.8,-.46),osc,.01)
    P=cuadernillo(); c0,c1=DESLIZA,74
    for f in range(1,n+1):
        t=min(1,(f+16)/(c1+16)); e=1-(1-t)**3.2; P.location=mezcla((.27,.60,0),(.012,.0,0),e); P.rotation_euler=(0,0,mezcla(-.62,-.085,e)); P.keyframe_insert('location',frame=f); P.keyframe_insert('rotation_euler',frame=f)
    cafe=mat('Chocolate',(.125,.050,.022),.16,ior=1.36,sss=.3,radio=(1,.5,.25),sesc=.004); porc=None
    for k,(x,y,g,na) in enumerate(((-.185,.12,2.5,'circular_03|small_01'),(.385,.335,.7,'circular_04|small_02'))):
        j=modelo('tea_set_01','2k')
        for o in list(mallas(j)):
            if not any(q in o.name for q in(na.split('|')[0] if 'saucer' in o.name else '@',na.split('|')[1] if 'cup_small' in o.name else '@')): bpy.data.objects.remove(o); continue
            xs=[v.co for v in o.data.vertices]; cx=(min(v.x for v in xs)+max(v.x for v in xs))/2; cy=(min(v.y for v in xs)+max(v.y for v in xs))/2
            if 'cup' in o.name:   # la boca es el anillo mas alto
                zt=max(v.z for v in xs); r=[v for v in xs if v.z>zt-.004]; cx=(min(v.x for v in r)+max(v.x for v in r))/2; cy=(min(v.y for v in r)+max(v.y for v in r))/2; ra=(max(v.x for v in r)-min(v.x for v in r))/2
            if 'cup' in o.name: cup=o
            o.parent=None; o.matrix_world=Matrix.Identity(4); o.data.transform(Matrix.Translation((-cx,-cy,0))); o.matrix_world=Matrix.Translation((x,y,.0075 if 'cup' in o.name else .001))@Matrix.Rotation(g,4,'Z')
        if k==0:
            pv=[v.co for v in cup.data.vertices if abs(v.co.z-.0585)<.004]; ra=sorted(math.hypot(v.x,v.y) for v in pv)[len(pv)//4]/.90-.0034; V=[(0,0,0)]+[(math.cos(a*math.tau/48)*ra*.90,math.sin(a*math.tau/48)*ra*.90,0) for a in range(48)]; q=malla('Liquido',V,[(0,1+a,1+(a+1)%48) for a in range(48)],cafe,True); q.location=(x,y,.066)
            vapor((x,y,.064),.19,.075,n,(0,-.62,.3),.32,(1,.86,.66),1)
    g=modelo('round_spectacles','2k',(-.065,.355,.024),(0,0,-.35)); poner_vidrio(g)
    d=Vector((.80,-.62,-.52)); so=luz('SUN',tuple(-d*5),6.2,(0,0,0),.010,(1,.69,.38))
    hojas(tuple(Vector((.05,.05,0))-d*1.6),tuple(d),n,170,(1.5,1.3),11,.075,.05)
    luz('AREA',(-1.4,1.3,.9),7,(0,.1,0),.9,(1,.78,.52)); luz('AREA',(1.2,-.7,1.1),1.1,(0,0,0),1.2,(.62,.74,1))
    polvo(150,(0,.25,.22),(.9,.8,.35),.00045,(.012,.004,.006))
    c=camara((.05,-.52,.40),(.02,.045,.018),50,foco=(.012,.0,.004),f=2.8); recorrido(c,[(1,(.075,-.66,.275),(.045,.10,.030)),(n,(.006,-.575,.280),(.006,.038,.018))],.0015,foco=False)
    for f in range(1,n+1):
        s.frame_set(f); c.data.dof.focus_distance=(c.matrix_world.inverted()@P.matrix_world@Vector((0,.045,.004))).z*-1; c.data.dof.keyframe_insert('focus_distance',frame=f)
def poner_vidrio(g):
    v=mat('Lente',(1,1,1),.02,trans=1,ior=1.05)
    for o in mallas(g):
        for i,m in enumerate(o.data.materials):
            if 'glass' in m.name: o.data.materials[i]=v
