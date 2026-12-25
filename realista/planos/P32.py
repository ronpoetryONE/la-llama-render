from nucleo import *
from granos import *
AJUSTES=dict(muestras=40,paso=1)
# Figuras de Chladni en una placa cuadrada de bordes libres, sujeta por el centro:
#   w(x,y)=cos(m pi x)cos(n pi y)+cos(n pi x)cos(m pi y),  x,y en [0,1].  Los granos saltan donde |w| es grande y descansan donde w=0.
L=.26
def onda(p,m,n):
    c,s,pi=np.cos,np.sin,np.pi; x,y=p[:,0]*pi,p[:,1]*pi
    w=c(m*x)*c(n*y)+c(n*x)*c(m*y); gx=-pi*(m*s(m*x)*c(n*y)+n*s(n*x)*c(m*y)); gy=-pi*(n*c(m*x)*s(n*y)+m*c(n*x)*s(m*y)); return w,gx,gy
def simular(N,F,partes,sem=11):
    """partes=[(cuadro_ini,cuadro_fin,m,n)]: tramos en que la placa suena. Devuelve posiciones por cuadro."""
    r=np.random.default_rng(sem); p=r.random((N,2))*.985+.0075
    # al comienzo el polvo no es uniforme: puñados caidos al azar
    ruido=np.array([noise.noise(Vector((a*5,b*5,2)))+.5*noise.noise(Vector((a*14,b*14,7))) for a,b in p[:,:]]); q=r.random(N)<np.clip(.55+ruido*.9,.12,1); k=~q; p[k]=p[r.integers(0,N,k.sum())]+r.normal(0,.012,(k.sum(),2)); p=np.clip(p,.006,.994)
    ag=r.random(N)**1.4*.8+.35; anc=np.abs(r.normal(0,.0062,N)); lado=r.choice((-1,1),N); fase=r.random(N)*6.28; A=partes[1][0]; T0,T1=A-3,A+17; ini=r.random(N)*4; dur=8+r.random(N)*8; hop=.25+r.random(N)**2; vel=r.random(N)*.9+.75; sal=[]
    for f in range(1,F+1):
        z=np.zeros(N)
        if f==T0: org=p.copy(); des=p+r.normal(0,.105,(N,2)); des=np.abs(des); des=1-np.abs(1-des); des=np.clip(des,.006,.994)      # cambia la nota: la figura estalla y la arena vuelve a repartirse
        if T0<=f<=T1:
            u=np.clip((f-T0-ini)/dur,0,1)[:,None]; vivo=u[:,0]<1; p=np.where(vivo[:,None],org+(des-org)*(1-(1-u)**1.6),p) if f>T0 else p; z=(4*u*(1-u))[:,0]*hop*.030
            if f<T1-6: sal.append(np.column_stack((p,z)).astype('f')); continue
        for a,b,m,n in partes:
            if a<=f<=b:
                fuerza=suave((f-a)/8)*suave((b-f)/16)
                for _ in range(3):
                    w,gx,gy=onda(p,m,n); g=np.hypot(gx,gy)+1.2; d=(np.abs(w)/g-anc)                # distancia a su sitio en la linea nodal
                    paso=np.clip(d*.055*ag,-.004,.0062)*fuerza; s=np.sign(w); p[:,0]-=s*gx/g*paso; p[:,1]-=s*gy/g*paso
                    p+=r.normal(0,1,(N,2))*(.00012+.0026*np.minimum(1,np.abs(w)*.9))[:,None]*fuerza
                    p=np.where(p<.006,.012-p,p); p=np.where(p>.994,1.988-p,p)
                z=z+np.abs(np.sin(f*1.9*vel+fase))**1.5*np.minimum(1,np.abs(w)*.75)*fuerza*ag*.011+.0009*fuerza*np.minimum(1,np.abs(w)*3)*r.random(N)
        sal.append(np.column_stack((p,z)).astype('f'))
    return sal
def construir(s,n):
    N=135000; r=np.random.default_rng(5); rad=np.clip(r.lognormal(np.log(.00023),.24,N),.00013,.00046)
    C=simular(N,n,[(9,62,2,4),(68,133,4,10)]); esp=.003
    def pos(f):
        c=C[max(0,min(n-1,f-1))]; x=(c[:,0]-.5)*L; y=(c[:,1]-.5)*L
        g=520; cel=(np.clip((c[:,0]*g).astype(int),0,g-1)*g+np.clip((c[:,1]*g).astype(int),0,g-1)); orden=np.argsort(cel,kind='stable'); cs=cel[orden]; ini=np.r_[0,np.flatnonzero(np.diff(cs))+1]; rango=np.empty(N); lon=np.diff(np.r_[ini,N]); rango[orden]=np.arange(N)-np.repeat(ini,lon)
        monton=np.minimum(rango,9)*.00030                                                   # se apilan: las lineas tienen lomo
        return np.column_stack((x,y,rad+monton+c[:,2]))
    a=nube('Arena',rad,mat_arena(),pos); tono(a,r.random(N))
    # placa de acero pavonado, columna y mesa
    M=mat('Pavonado',(.012,.013,.015),.34,.85); T=M.node_tree; b=T.nodes['Principled BSDF']; tc=T.nodes.new('ShaderNodeTexCoord'); mp=T.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,420,9); t=T.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=3; t.inputs['Detail'].default_value=6
    T.links.new(tc.outputs['Object'],mp.inputs[0]); T.links.new(mp.outputs[0],t.inputs['Vector']); mr=T.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.22; mr.inputs[4].default_value=.5; T.links.new(t.outputs[0],mr.inputs[0]); T.links.new(mr.outputs[0],b.inputs['Roughness'])
    bu=T.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; bu.inputs['Distance'].default_value=.0004; T.links.new(t.outputs[0],bu.inputs['Height']); T.links.new(bu.outputs[0],b.inputs['Normal'])
    caja((L,L,esp),(0,0,-esp/2),M,.0007)
    lat=mat('Laton',(.55,.36,.14),.32,1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.011,depth=.09,location=(0,0,-.048)); poner(bpy.context.object,lat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=.05,depth=.012,location=(0,0,-.092)); o=bpy.context.object; poner(o,lat); q=o.modifiers.new('B','BEVEL'); q.width=.003; q.segments=3
    plano(3,(0,.6,-.098),pbr('dark_wood','2k',1.1,.8,tinte=(.17,.12,.10),rug=.8))
    lampara((-.245,.17,-.098),energia=7,rot=.5,semilla=3)
    a=luz('AREA',(-.46,.03,.15),15,(.05,0,0),.05,(1,.60,.30)); b=luz('AREA',(.40,.80,.42),1.8,(0,0,0),.30,FRIO); a.visible_glossy=False
    polvo(160,(-.05,.05,.10),(.6,.5,.25),.00035,(.01,-.005,.012))
    c=camara((.02,-.42,.13),(0,0,0),50,foco=(0,-.02,0),f=4)
    recorrido(c,[(1,(.07,-.33,.075),(-.040,.03,.006),50),(n,(.0,-.60,.60),(-.022,.012,0),47)],.0008)
