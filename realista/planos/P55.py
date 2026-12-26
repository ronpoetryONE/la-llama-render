from nucleo import *
from origen import *
from lago import juncos
from halo import halo
AJUSTES=dict(muestras=40,paso=1)
SONIDOS=[(1,'v2_aire',.16,'largo')]
FORMA=98         # «casualidad» termina de decirse cuando el enjambre ya es una llama
N=42000
def spline(P,s):
    """Catmull-Rom sobre puntos de control; s 0..1."""
    P=np.asarray(P,float); n=len(P)-1; x=np.clip(s,0,.99999)*n; i=x.astype(int); u=(x-i)[:,None]; g=lambda j:P[np.clip(j,0,n)]
    a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return .5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
def construir(s,n):
    # Lo que parecia azar se ordena: miles de estorninos sobre el agua se recogen, por un instante, en la forma de la llama.
    AZ=.155; cielo_oro('belfast_sunset_puresky',.165,comprime=7.0,az=.015,res='8k',tinte=(1.05,.86,.66),sat=1.32,gama=1.30,alto=(.55,.58,.90))
    s.cycles.adaptive_threshold=.04
    agua(6000,onda=.012,escala=.35,vel=.25,color=(.006,.008,.012))
    aire_=dict(cerca=(.030,.022,.026),lejos=(.17,.095,.052),oro=(.42,.17,.035),az=.06,abre=.25)
    cerro(2600,-2600,2600,95,3.1,700,alto=150,cerca=(.17,.105,.085),lejos=(.33,.19,.095),oro=(.45,.20,.05),az=.06,abre=.25)
    arboleda(760,-560,560,17,5,alto=24,**aire_)
    arboleda(330,-260,-10,11,9,forma=lambda x:min(1,max(0,(-10-x)/75))**.8,alto=26,cerca=(.012,.010,.013),lejos=(.055,.034,.026),oro=(.16,.06,.012),az=AZ,abre=.2)
    # ---- el enjambre
    def radio_b(q): return 13.6*np.interp(q,[0,.05,.16,.30,.45,.60,.75,.88,1],[.16,.42,.86,1.0,.88,.62,.36,.16,.03])
    r=np.random.default_rng(12); D=155.; X=lambda q:q*D; C=en_az(AZ,D)      # plano del enjambre, a 155 m
    qq=np.linspace(0,1,2000); w=radio_b(qq)**1.45+1.2; S=np.interp((np.arange(N)+.5)/N,np.cumsum(w)/w.sum(),qq); ro=np.sqrt(r.random(N))*.98; ro=np.where(r.random(N)<.07,ro*r.uniform(1.0,1.9,N),ro); ph=r.uniform(0,6.283,N); wo=r.uniform(.75,1.25,N)*(1-.35*ro); fase=r.uniform(0,6.283,N); ale=r.uniform(5.2,7.4,N); plan=r.random(N)
    A=[(-92,10,17),(-66,0,33),(-44,-14,22),(-20,4,15),(4,14,30),(26,0,43),(50,-16,34),(74,6,24)]        # cinta suelta que cruza el cielo
    M=[(-40,0,12),(-22,-8,16),(-4,2,12),(8,10,20),(5,4,30),(-12,-6,36),(-12,0,46),(6,4,50)]             # se enrosca
    B=[(1.5,0,4.5),(1,0,10),(-.5,0,17),(0,0,24),(2.2,0,31),(1.6,0,38),(-1.6,0,45),(1.2,0,53)]          # la llama
    gr=np.array([noise.noise(Vector((q*7,3.3,1))) for q in np.linspace(0,1,200)]); q2=np.linspace(0,1,200)
    F1=Flujo(3,62,10,.42); F2=Flujo(8,21,14,.9); F3=Flujo(21,7,14,1.6)
    e=lambda a,b,x:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip((x-a)/(b-a),0,1))
    def pos(f):
        t=f/24; q=S+.013*np.sin(2*np.pi*(2.6*S-.55*t))+.0045*np.sin(2*np.pi*(6.3*S+.8*t+1)); q=np.clip(q,0,1)      # ondas de densidad que recorren la bandada
        m1=e(-22,66,f-14*(1-S)); m2=e(34,FORMA,f-10*S)
        c=(spline(A,q)*(1-m1)[:,None]+spline(M,q)*m1[:,None]); c=c*(1-m2)[:,None]+spline(B,q)*m2[:,None]
        ra=(7.6+5.5*np.interp(q,q2,gr))*np.sin(np.pi*np.clip(q,.02,.98))**.5; rm=(8.2+4*np.interp(q,q2,gr))*np.sin(np.pi*np.clip(q,.02,.98))**.45
        R=(ra*(1-m1)+rm*m1)*(1-m2)+radio_b(q)*m2; a=ph+wo*t*1.05; vert=1-.9*m2     # eje del giro: el de la cinta, y vertical en la llama
        x=R*ro*np.cos(a); y=R*ro*np.sin(a)*1.05; p=c+np.stack([x*(.35+.65*m2),y,x*.72*vert],1)
        k=(1-.80*m2)[:,None]; p=p+F1(p,t)*8.5*k+F2(p,t)*(3.6*k+.0)+F2(p*1.0+9,t)*1.0*m2[:,None]*np.interp(q,[0,.4,1],[.3,1.,2.0])[:,None]+F3(p,t)*.55
        p[:,2]=np.maximum(p[:,2],2.2+plan*2); return p*np.array([1,1,1.])+np.array(C)
    # ave: cuerpo ahusado, cola corta y alas triangulares de dos tramos (envergadura 40 cm)
    E=1.12; cu=np.array([(.105,0,0),(.02,.024,0),(.02,-.024,0),(.02,0,.022),(.02,0,-.022),(-.075,.012,0),(-.075,-.012,0),(-.115,.022,0),(-.115,-.022,0)])*E
    ala=np.array([(.050,.018,0),(-.030,.018,0),(.045,.095,0),(-.022,.090,0),(-.012,.205,0)])*E
    nv=len(cu)+10; tri=[(0,1,3),(0,3,2),(0,4,1),(0,2,4),(5,3,1),(6,2,3),(5,6,3),(5,1,4),(6,4,2),(5,4,6),(5,7,8),(5,8,6)]
    for b in(9,14): tri+=[(b,b+1,b+3),(b,b+3,b+2),(b+2,b+3,b+4)]
    ca=(np.array(tri)[None]+np.arange(N)[:,None,None]*nv).reshape(-1,3)
    me=bpy.data.meshes.new('Bandada'); me.vertices.add(N*nv); me.loops.add(ca.size); me.polygons.add(len(ca)); me.loops.foreach_set('vertex_index',ca.ravel()); me.polygons.foreach_set('loop_start',np.arange(0,ca.size,3)); me.polygons.foreach_set('loop_total',np.full(len(ca),3)); me.update()
    o=bpy.data.objects.new('Bandada',me); s.collection.objects.link(o); me.materials.append(mat('Pluma',(.020,.015,.014),.55))
    def cuadro(f):
        p=pos(f); v=(pos(f+.5)-pos(f-.5))*24; v+=np.array([1.5,0,0]); vn=v/np.maximum(np.linalg.norm(v,axis=1),1e-6)[:,None]; ac=(pos(f+2)-2*p+pos(f-2))*144
        up=np.array([0,0,9.8])+ac*.8; la=np.cross(up,vn); la/=np.maximum(np.linalg.norm(la,axis=1),1e-6)[:,None]; zz=np.cross(vn,la); t=f/24
        plane=np.clip(np.sin(t*1.3*2+fase*3)*2.2-.6,0,1); fl=np.sin(2*np.pi*ale*t+fase)*(1-plane)*.95+.10; f2=fl+np.sin(2*np.pi*ale*t+fase-.9)*(1-plane)*.55
        W=np.zeros((N,nv,3),np.float32); g=lambda L:vn[:,None,:]*L[...,0:1]+la[:,None,:]*L[...,1:2]+zz[:,None,:]*L[...,2:3]
        W[:,:9]=g(np.broadcast_to(cu,(N,9,3)))
        for b,sg in((9,1),(14,-1)):
            L=np.zeros((N,5,3)); L[...,0]=ala[:,0]; d=ala[:,1]-ala[0,1]; d1=np.minimum(d,.080*E); d2=d-d1; L[...,1]=sg*(ala[0,1]+d1*np.cos(fl)[:,None]+d2*np.cos(f2)[:,None]); L[...,2]=d1*np.sin(fl)[:,None]+d2*np.sin(f2)[:,None]; W[:,b:b+5]=g(L)
        me.vertices.foreach_set('co',(W+p[:,None,:]).astype(np.float32).ravel()); me.update()
    al_cuadro(cuadro)
    ne=mat('JuncoNoche',(.010,.008,.008),.8); juncos((-1.75,3.6,0),46,.50,(.7,1.75),3,ne); juncos((-2.6,4.6,0),40,.6,(.7,1.6),8,ne); juncos((2.55,4.4,0),24,.42,(.5,1.15),5,ne)
    halo(.16,.55,1.0)
    c=camara((0,-1,1.25),(0,100,16),33,foco=60.,f=2.2)
    recorrido(c,[(1,(-.35,-1,1.25),(3,100,14.2)),(n,(.10,.25,1.32),(4.5,100,16.6))],.004,foco=False)
