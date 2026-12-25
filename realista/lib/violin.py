"""Violin de cerca (P40): medidas reales en metros. Eje Y a lo largo (y=0 boton, y=.355 mango), Z hacia afuera de la tapa, puente en y=.195."""
from bloquef import *
from bloquef import _ruido,_rango,_op,_color
MM=.001; PUENTE=195.0
def curva(P,k=14):
    """Catmull-Rom centripeta por los puntos P (mm)."""
    P=[np.array(p,float) for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for j in range(k): t=j/k; out.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return out+[tuple(P[-1])]
def media_silueta():
    inf=curva([(0,0),(22,.9),(46,5.8),(70,18),(90,39),(101.2,63),(103.6,82),(100.2,101),(93,116),(88.6,126),(89.4,133),(93.5,139.5)])
    ce=curva([(92.2,141.8),(82,143.6),(70,151),(60.5,166),(55.8,187),(56.2,205),(61,219),(69,228),(76.5,231.4),(81.2,232.6)])
    sup=curva([(82.2,235.2),(77.6,241),(76.4,249),(79,262),(82.8,276),(84,290),(80.5,309),(70,328),(52,343.5),(30,351.5),(12,354.6),(0,355)])
    return inf+ce+sup
def sdf_pol(P,X,Y):
    """Distancia con signo a un poligono (negativa dentro)."""
    P=np.array(P,float); Q=np.roll(P,-1,0); sh=X.shape; x=X.ravel(); y=Y.ravel(); d=np.full(x.size,1e9); I=np.zeros(x.size,bool)
    for (ax,ay),(bx,by) in zip(P,Q):
        ux,uy=bx-ax,by-ay; L=ux*ux+uy*uy
        if L<1e-14: continue
        h=np.clip(((x-ax)*ux+(y-ay)*uy)/L,0,1); d=np.minimum(d,(x-ax-h*ux)**2+(y-ay-h*uy)**2)
        if ay!=by: c=((ay>y)!=(by>y))&(x<(bx-ax)*(y-ay)/(by-ay)+ax); I^=c
    d=np.sqrt(d); return np.where(I,-d,d).reshape(sh)
EFE=curva([(21.4,228.5),(23.0,232.0),(27.2,234.6),(31.4,232.6),(33.3,226),(34.2,216),(35.6,197),(37.2,179),(38.6,168.5),(41.2,161.2),(45.8,158.0),(50.4,160.2),(52.0,164.5)],8)
def sdf_efe(X,Y):
    n=len(EFE)-1; d=np.full(X.shape,1e9)
    def w(t): return .55+2.55*max(0,math.sin(math.pi*min(1,max(0,(t-.10)/.80))))**.9
    for i in range(n): d=np.minimum(d,sdf_capsula(X,Y,EFE[i],EFE[i+1],w(i/n),w((i+1)/n)))
    d=np.minimum(d,np.hypot(X-21.6,Y-226.4)-3.15); d=np.minimum(d,np.hypot(X-48.4,Y-166.6)-4.1)
    for q,xc in((1,38.6),(-1,32.6)):   # muescas centrales
        d=np.minimum(d,np.maximum(np.abs(Y-196)-.9+np.abs(X-xc)*.38,np.abs(X-xc)-1.9+0*Y))
    return d
class Tapa:
    def __init__(s,paso=.6):
        H=media_silueta(); s.sil=H+[(-x,y) for x,y in reversed(H[1:-1])]; s.paso=paso; s.xs=np.arange(-108,108+paso,paso); s.ys=np.arange(-3,358+paso,paso); X,Y=np.meshgrid(s.xs,s.ys,indexing='ij'); s.X,s.Y=X,Y
        s.F=sdf_pol(s.sil,X,Y); s.E=sdf_efe(np.abs(X),Y); d=np.maximum(-s.F,0)
        h=15.2*(1-np.exp(-(d/27)**1.45))*(.86+.14*np.sin(np.pi*np.clip(Y/355,0,1)))
        for _ in range(60): h[1:-1,1:-1]=(h[1:-1,1:-1]*4+h[:-2,1:-1]+h[2:,1:-1]+h[1:-1,:-2]+h[1:-1,2:])/8
        h+=-.75*np.exp(-((d-7)/3.6)**2)+.55*np.exp(-(d/3.2)**2); r=1.5; h-=np.where(d<r,r-np.sqrt(np.maximum(0,r*r-(r-d)**2)),0)
        de=np.maximum(s.E,0); h-=.45*np.exp(-de/.22); s.h=h
    def z(s,x,y):
        i=(x-s.xs[0])/s.paso; j=(y-s.ys[0])/s.paso; a,b=int(i),int(j); u,v=i-a,j-b; h=s.h; return (h[a,b]*(1-u)+h[a+1,b]*u)*(1-v)+(h[a,b+1]*(1-u)+h[a+1,b+1]*u)*v
    def malla(s,m,mc,grueso=3.0):
        G=np.maximum(s.F,-s.E); G=np.where(np.abs(G)<1e-9,1e-9,G); V=[];d=[];C=[];ix={}
        def nodo(i,j):
            k=(i,j,0)
            if k not in ix: ix[k]=len(V); V.append((s.xs[i],s.ys[j],s.h[i,j])); d.append(-s.F[i,j])
            return ix[k]
        def corte(i,j,h):
            k=(i,j,1+h)
            if k not in ix:
                i2,j2=(i+1,j) if h else (i,j+1); t=G[i,j]/(G[i,j]-G[i2,j2]); f=lambda A:A[i,j]+(A[i2,j2]-A[i,j])*t; ix[k]=len(V); V.append((s.xs[i]+(s.xs[i2]-s.xs[i])*t,s.ys[j]+(s.ys[j2]-s.ys[j])*t,f(s.h))); d.append(max(0,-f(s.F)))
            return ix[k]
        I=G<0; n=I[:-1,:-1].astype(int)+I[1:,:-1]+I[1:,1:]+I[:-1,1:]
        for i,j in np.argwhere(n>0):
            if n[i,j]==4: C.append((nodo(i,j),nodo(i+1,j),nodo(i+1,j+1),nodo(i,j+1))); continue
            K=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; E=[(i,j,1),(i+1,j,0),(i,j+1,1),(i,j,0)]; p=[]
            for k in range(4):
                if I[K[k]]: p.append(nodo(*K[k]))
                if I[K[k]]!=I[K[(k+1)%4]]: p.append(corte(*E[k]))
            if len(p)>2: C.append(tuple(p))
        nt=len(C); us={}
        for c in C:
            for a,b in zip(c,c[1:]+c[:1]): us[(a,b)]=1
        bor=[(a,b) for a,b in us if (b,a) not in us]; aba={}
        def ab(a):
            if a not in aba: aba[a]=len(V); x,y,z=V[a]; V.append((x,y,z-grueso)); d.append(d[a])
            return aba[a]
        for a,b in bor: C.append((b,a,ab(a),ab(b)))
        o=malla('Tapa',[(x*MM,y*MM,z*MM) for x,y,z in V],C,m,True); me=o.data; me.materials.append(mc); at=me.attributes.new('borde','FLOAT','POINT'); at.data.foreach_set('value',np.array(d,'f'))
        mi=np.zeros(len(C),'i'); mi[nt:]=1; me.polygons.foreach_set('material_index',mi); me.set_sharp_from_angle(angle=math.radians(50)); return o
def abeto(tapa=True):
    """Abeto barnizado a mano: veta de anillos finos, poros, barniz ambar rojizo gastado, filete en el borde y resina bajo las cuerdas."""
    M=mat('Abeto',(.5,.2,.05),.35,capa=1,ior=1.5); N=M.node_tree; b=N.nodes['Principled BSDF']; K=N.links.new; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(tc,sx.inputs[0])
    def mp(x,y,z=1):
        m=N.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(x,y,z); K(tc,m.inputs[0]); return m.outputs[0]
    on=_ruido(N,mp(22,3),1,3); on2=_ruido(N,mp(160,9),1,3); fas=_op(N,'ADD',_op(N,'MULTIPLY',sx.outputs[0],820),_op(N,'ADD',_op(N,'MULTIPLY',on,5),_op(N,'MULTIPLY',on2,.7))); fr=_op(N,'FRACT',fas)
    ani=_op(N,'MULTIPLY',_op(N,'POWER',fr,4.5),_rango(N,fr,.93,1,1,0)); poro=_ruido(N,mp(2600,70,300),1,3,.7); seda=_ruido(N,mp(55,420,60),1,3); man=_ruido(N,mp(26,17,20),1,5,.6); gr=_ruido(N,mp(9,7),1,4)
    c=_color(N,(.60,.215,.045),(.34,.075,.015),_rango(N,gr,.35,.65,0,1)); c=_color(N,c,(.74,.36,.11),_op(N,'MULTIPLY',_rango(N,man,.52,.70,0,1),.5)); c=_color(N,c,(.17,.040,.010),_op(N,'MULTIPLY',ani,.72)); c=_color(N,c,(.20,.06,.018),_op(N,'MULTIPLY',_rango(N,poro,.56,.75,0,1),.45)); c=_color(N,c,(1,.78,.5),_op(N,'MULTIPLY',_rango(N,seda,.55,.75,0,1),.10))
    at=N.nodes.new('ShaderNodeAttribute'); at.attribute_name='borde'; d=at.outputs['Fac']
    def banda(a,b_,s=.10): return _op(N,'MULTIPLY',_rango(N,d,a-s,a+s,0,1),_rango(N,d,b_-s,b_+s,1,0))
    c=_color(N,c,(.10,.03,.01),_op(N,'MULTIPLY',_rango(N,d,0,14,.75,0),.8)); c=_color(N,c,(.010,.007,.005),banda(3.9,4.4)); c=_color(N,c,(.62,.40,.18),banda(4.4,4.9)); c=_color(N,c,(.010,.007,.005),banda(4.9,5.4))
    # polvo de resina entre el puente y el diapason
    y=_op(N,'ABSOLUTE',_op(N,'SUBTRACT',sx.outputs[1],.222)); x=_op(N,'ABSOLUTE',sx.outputs[0]); zr=_op(N,'MULTIPLY',_rango(N,y,.012,.040,1,0),_rango(N,x,.012,.034,1,0)); rp=_ruido(N,mp(1500,1500,1500),1,3,.8); rb=_ruido(N,mp(90,120),1,4,.7)
    res=_op(N,'MULTIPLY',zr,_op(N,'MULTIPLY',_rango(N,rp,.45,.62,0,1),_rango(N,rb,.38,.62,.15,1))); c=_color(N,c,(.86,.80,.70),_op(N,'MULTIPLY',res,.62)); K(c,b.inputs['Base Color'])
    ray=_ruido(N,mp(900,35),1,3,.7); ray2=_ruido(N,mp(60,1100),1,2,.7); K(_op(N,'ADD',_op(N,'ADD',.045,_op(N,'MULTIPLY',res,.6)),_op(N,'ADD',_rango(N,ray,.55,.8,0,.12),_rango(N,man,.45,.75,0,.13))),b.inputs['Coat Roughness'])
    h=_op(N,'ADD',_op(N,'MULTIPLY',ani,-.55),_op(N,'ADD',_op(N,'MULTIPLY',poro,.35),_op(N,'ADD',_op(N,'MULTIPLY',ray,.12),_op(N,'MULTIPLY',ray2,.12)))); bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.45; bu.inputs['Distance'].default_value=.00010; K(h,bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal'])
    bc=N.nodes.new('ShaderNodeBump'); bc.inputs['Strength'].default_value=.22; bc.inputs['Distance'].default_value=.00010; K(h,bc.inputs['Height']); K(bc.outputs[0],b.inputs['Coat Normal']); return M
def arce(color=(.62,.36,.15),osc=(.36,.17,.06),capa=0):
    """Arce: flameado transversal y vetitas cortas."""
    M=mat('Arce',color,.42,capa=capa); N=M.node_tree; b=N.nodes['Principled BSDF']; K=N.links.new; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    def mp(x,y,z):
        m=N.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(x,y,z); K(tc,m.inputs[0]); return m.outputs[0]
    a=_ruido(N,mp(130,900,2400),1,4,.65); f=_ruido(N,mp(170,60,30),1,3); c=_color(N,color,osc,_rango(N,a,.42,.72,0,.85)); c=_color(N,c,tuple(min(1,q*1.35) for q in color),_rango(N,f,.48,.62,0,.45)); s=_ruido(N,mp(140,140,140),1,5,.6); c=_color(N,c,tuple(q*.4 for q in osc),_rango(N,s,.55,.75,0,.6)); K(c,b.inputs['Base Color'])
    bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.00012; K(a,bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal']); return M
def ebano():
    M=mat('Ebano',(.012,.009,.008),.28); N=M.node_tree; b=N.nodes['Principled BSDF']; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; m=N.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(900,25,300); N.links.new(tc,m.inputs[0]); a=_ruido(N,m.outputs[0],1,3); N.links.new(_rango(N,a,.3,.7,.20,.42),b.inputs['Roughness']); return M
CX=(-16.8,-5.6,5.6,16.8); ARRIBA=33.4
def ztop(x): return ARRIBA-(42-math.sqrt(42*42-x*x))
def puente(T,m):
    izq=curva([(20.9,0),(20.6,1.4),(18.0,3.0),(16.4,5.6),(16.9,8.6),(18.7,11.2),(20.4,13.2)],8)+curva([(20.0,15.6),(18.0,17.0),(17.6,19.4),(19.0,22.4),(19.9,25.4),(19.6,28.0)],8)
    arr=[(x,ztop(x)) for x in np.linspace(19.2,0,30)]; aba=curva([(0,7.0),(3.6,6.5),(7.0,4.6),(9.0,2.0),(9.6,0)],6); H=aba+izq+arr
    P=H+[(-x,z) for x,z in reversed(H[1:-1])]
    def f(X,Z):
        d=sdf_pol(P,X,Z); A=np.abs(X); k=np.minimum(np.hypot(A-11.6,Z-14.6)-2.75,sdf_capsula(A,Z,(12,14.8),(23,14.6),1.3,.8)); k=np.minimum(k,np.hypot(A-11.2,Z-11.6)-1.1)
        c=np.minimum(np.hypot(A-1.75,Z-18.8)-2.15,np.maximum(A*.80+(18.0-Z)*.60-2.9,np.maximum(Z-18.6,13.4-Z))); c=np.minimum(c,np.hypot(A-3.4,Z-17.2)-.8)
        for x in CX: k=np.minimum(k,np.hypot(X-x,Z-ztop(x)-.12)-.5)
        return np.maximum(d,-np.minimum(k,c))
    o=chapa('Puente',[[(x*MM,z*MM) for x,z in L] for L in contorno(f,-22,22,-1,35,.16)],4.4*MM,.28*MM,m,-2.2*MM,2); z0=T.z(15,PUENTE)
    for v in o.data.vertices:
        x,z,t=v.co.x/MM,v.co.y/MM,v.co.z/MM; t*=1-.66*max(0,min(1,z/33)); zz=z+z0+(T.z(x,PUENTE+t)-z0)*max(0,1-z/2.6); v.co=(x*MM,(PUENTE+t)*MM,zz*MM)
    o.data.update(); o.data.flip_normals(); return o
def encoger(P,d):
    """Desplaza el contorno cerrado hacia adentro una distancia d (por normales suavizadas)."""
    P=np.array(P); T_=np.roll(P,-4,0)-np.roll(P,4,0); L=np.hypot(T_[:,0],T_[:,1])[:,None]+1e-9; N_=np.stack([-T_[:,1],T_[:,0]],1)/L; return P+N_*d
def cuerda(p,q,r,m,nombre='Cuerda',n=60,forma=None):
    cv=bpy.data.curves.new(nombre,'CURVE'); cv.dimensions='3D'; cv.bevel_depth=r*MM; cv.bevel_resolution=5; cv.materials.append(m); sp=cv.splines.new('POLY'); sp.points.add(n)
    for i in range(n+1):
        t=i/n; w=Vector(p)*(1-t)+Vector(q)*t
        if forma: w=w+forma(t)
        sp.points[i].co=(*(w*MM),1)
    o=bpy.data.objects.new(nombre,cv); bpy.context.scene.collection.objects.link(o); return o
