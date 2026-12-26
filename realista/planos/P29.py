from nucleo import *
from oficina import *
AJUSTES=dict(muestras=24,paso=4)
SONIDOS=[]
# El otro lado del escritorio: el sillon vacio del apostol contra la ventana; afuera llueve sobre Londres. La luz se abre paso y descubre el libro cerrado.
def capitone(p,a=.118,b=.150,hondo=.020):
    """Respaldo de cuero abotonado: un acolchado en rombos que se calca sobre la tapiceria del sillon (solo donde la foto es tela) y se hunde en cada boton."""
    o=mallas(p)[0]; me=o.data; im=next(x.image for x in me.materials[0].node_tree.nodes if x.type=='TEX_IMAGE' and '_diff' in x.image.name); w,h=im.size; px=np.empty(w*h*4,'f'); im.pixels.foreach_get(px); px=px.reshape(h,w,4)[:,:,:3]@np.array([.2126,.7152,.0722],'f')
    x0,x1,z0,z1=-.36,.36,.46,1.08; nx,nz=288,248; Y=np.full((nz+1,nx+1),np.nan); T=np.zeros((nz+1,nx+1)); uv=me.uv_layers[0].data; from mathutils.geometry import barycentric_transform as bari
    for j in range(nz+1):
        for i in range(nx+1):
            x,z=x0+(x1-x0)*i/nx,z0+(z1-z0)*j/nz; ok,q,nn,k=o.ray_cast(Vector((x,-.05,z)),Vector((0,1,0)))
            if not ok or nn.y>-.25: continue
            f=me.polygons[k]; L=list(f.loop_indices); mejor=None
            for t in range(1,len(L)-1):
                A,B,C=[me.vertices[me.loops[L[c]].vertex_index].co for c in(0,t,t+1)]; ua,ub,uc=[Vector((*uv[L[c]].uv,0)) for c in(0,t,t+1)]; r=bari(q,A,B,C,ua,ub,uc); d=max(0,-min(r.x,r.y),max(r.x,r.y)-1)
                if mejor is None or d<mejor[0]: mejor=(d,r)
            r=mejor[1]; Y[j,i]=q.y; T[j,i]=px[int(r.y%1*h)%h,int(r.x%1*w)%w]>.20
    m=T*np.isfinite(Y)
    def difumina(q,k):
        for _ in range(3): 
            for ax in(0,1): c=np.cumsum(np.pad(q,[(k+1,k) if e==ax else (0,0) for e in(0,1)],'edge'),ax); q=(np.take(c,range(2*k+1,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-2*k-1),ax))/(2*k+1)
        return q
    m=(difumina(m,3)>.55)*1.0; m[:, [0,-1]]=0; m[[0,-1]]=0; bor=np.clip((difumina(m,5)-.50)/.42,0,1); bor=1-(1-bor)**2; Yb=np.where(np.isfinite(Y),Y,np.nanmax(Y)); xs=np.linspace(x0,x1,nx+1)[None]; zs=np.linspace(z0,z1,nz+1)[:,None]
    ru=np.array([[noise.noise(Vector((x*9,z*9,2)))*.006 for x in xs[0]] for z in zs[:,0]]); s=(xs+ru)/a+(zs-.80+ru)/b; t=(xs+ru)/a-(zs-.80+ru)/b
    ss,tt=np.abs(np.sin(np.pi*s)),np.abs(np.sin(np.pi*t)); alto=(np.minimum(ss,1)**.42)*(np.minimum(tt,1)**.42); dist=np.hypot(xs-(np.round(s)+np.round(t))*a/2,zs-.80-(np.round(s)-np.round(t))*b/2)
    ar=np.array([[noise.noise(Vector((x*34,z*13,5)))*.0016+noise.noise(Vector((x*16,z*60,9)))*.0010 for x in xs[0]] for z in zs[:,0]]); al=hondo*(alto-.25*np.exp(-(dist/.012)**2))+ar
    Yf=Yb-(.0015+np.maximum(al,-.004)+.006)*bor+.012*(1-bor)
    V=[(float(xs[0,i]),float(Yf[j,i]),float(zs[j,0])) for j in range(nz+1) for i in range(nx+1)]; c_=nx+1; C=[(j*c_+i,j*c_+i+1,(j+1)*c_+i+1,(j+1)*c_+i) for j in range(nz) for i in range(nx) if m[j:j+2,i:i+2].min()>0]
    cu=cuero((.150,.036,.016),.36,520,'CueroSillon',.45,.75,13); g=malla('Capitone',V,C,cu,True); g.parent=p
    for i in range(-8,9):       # botones forrados
        for j in range(-8,9):
            x,z=(i+j)*a/2,.80+(i-j)*b/2; k,l=round((x-x0)/(x1-x0)*nx),round((z-z0)/(z1-z0)*nz)
            if 2<k<nx-2 and 2<l<nz-2 and bor[l,k]>.55:
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=.0085,location=(x,float(Yf[l,k])-.001,z)); q=bpy.context.object; q.scale=(1,.5,1); q.data.shade_smooth(); poner(q,cu); q.parent=p
def ciudad(fuerza=2.3,y=13):
    """La torre del reloj entre chimeneas, fuera de foco (imagen propia: herramientas/londres_torre.py)."""
    M=bpy.data.materials.new('Ciudad'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); t=nodo(N,'ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{DAT}/londres_torre.jpg',check_existing=True); ga=nodo(N,'ShaderNodeGamma'); ga.inputs[1].default_value=1.25; e=nodo(N,'ShaderNodeEmission'); e.inputs[1].default_value=fuerza; N.links.new(t.outputs[0],ga.inputs[0]); N.links.new(ga.outputs[0],e.inputs[0]); N.links.new(e.outputs[0],N.nodes['Material Output'].inputs[0])
    o=malla('Ciudad',[(-4,y,-1),(4,y,-1),(4,y,3.5),(-4,y,3.5)],[(0,1,2,3)],M); u=o.data.uv_layers.new(name='UV')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
    o.visible_diffuse=False; o.visible_shadow=False; return e
def construir(s,n):
    q=materiales(); cuarto(q,estante=False); ventana(q,.16,2000,24,vel=.9,rmin=.0012,rmax=.0060); ciudad()
    escritorio(q); capitone(sillon((.02,2.50,0),math.radians(7)))
    x,y,_=ESC; z=TAPA+.0016
    lampara_banco(q,(x-.545,y+.16,z),.25,energia=13)
    libro_cerrado((x+.27,y-.20,z),(0,0,math.radians(-24)),color=(.060,.012,.008),q=q)
    gafas((x+.02,y-.17,z+.0232),(0,0,math.radians(197)))
    papeles(q,(x-.10,y-.16,z),.12,9); pluma(q,(x-.03,y-.285,z+.0042),(0,0,math.radians(28))); tintero(q,(x-.33,y+.05,z),.3)
    modelo('fancy_picture_frame_01','2k',(1.40,YV-.005,1.52),(0,0,0),1.15)
    # cielo encapotado que se abre: fria al principio, luego un rayo calido y bajo sobre el libro
    a=luz('AREA',(0,4.3,2.3),120,(0,1.6,.8),2.2,(.58,.74,1.0),tam_y=2.0); a.visible_camera=False; a.visible_transmission=False; anima(a.data,'energy',[(1,120),(110,120),(n,45)])
    r=luz('SPOT',(-.74,7.0,2.86),0,(x+.27,y-.20,z+.05),.05,(1,.56,.24),angulo=math.radians(8.5),mezcla=1); anima(r.data,'energy',[(1,0),(100,150),(180,5200),(n,6800)])
    k=luz('AREA',(-1.7,1.05,1.75),26,(.1,2.4,.85),.45,(1,.62,.34)); k.visible_glossy=True       # aplique calido a la izquierda: rasante sobre el cuero
    polvo(170,(x+.1,y+.35,1.15),(1.3,.9,.8),.00045,(.02,-.02,-.015),(1,.95,.85))
    c=camara((.16,.42,1.10),(.10,2.4,.88),40,foco=(.05,2.3,.9),f=2.0)
    recorrido(c,[(1,(-.06,.26,1.20),(.05,2.4,1.02)),(n,(.17,.52,1.12),(.15,2.4,.63))],.003,foco=False)
    anima(c.data.dof,'focus_distance',[(1,2.06),(95,1.98),(165,.88),(n,.84)]); anima(c.data.dof,'aperture_fstop',[(1,3.2),(95,2.8),(165,2.2),(n,2.2)])
