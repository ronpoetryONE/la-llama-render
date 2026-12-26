from nucleo import *
from origen import *
from lago import juncos
from halo import halo
AJUSTES=dict(muestras=40,paso=1)
FORMA=98         # «casualidad» termina de decirse cuando el enjambre ya es una llama
N=42000
GIRO=FORMA-34     # la mitad del ultimo giro: toda la bandada vira a la vez
SONIDOS=[(1,'v2_aire',.14,'largo'),(GIRO,'whooshSoft',.10)]
def spline(P,s):
    """Catmull-Rom sobre puntos de control; s 0..1."""
    P=np.asarray(P,float); n=len(P)-1; x=np.clip(s,0,.99999)*n; i=x.astype(int); u=(x-i)[:,None]; g=lambda j:P[np.clip(j,0,n)]
    a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return .5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
def rescoldo(k,c,bg,az,alt):
    """El sol acaba de ponerse justo ahi: un resplandor sin disco, mas ancho que alto, que crece cuando el enjambre se cierra. Es el corazon de la llama."""
    sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],k.n('ShaderNodeTexCoord').outputs['Generated']); a=k.m('DIVIDE',k.m('SUBTRACT',k.m('ARCTAN2',sx.outputs[0],sx.outputs[1]),az),1.35); z=k.m('SUBTRACT',sx.outputs[2],alt)
    r=k.m('SQRT',k.m('ADD',k.m('MULTIPLY',a,a),k.m('MULTIPLY',z,z))); g=k.m('ADD',k.m('MULTIPLY',k.m('EXPONENT',k.m('MULTIPLY',r,-1/.034)),7.5),k.m('MULTIPLY',k.m('EXPONENT',k.m('MULTIPLY',r,-1/.11)),2.2))
    q=k.n('ShaderNodeVectorMath',operation='SCALE'); q.inputs[0].default_value=(1.,.60,.20); k.pon(q.inputs['Scale'],k.m('MULTIPLY',g,k.valor([(1,.30),(FORMA,1.),(bpy.context.scene.frame_end,1.12)]))); k.pon(bg.inputs[0],k.mix(1.,c,q.outputs[0],'ADD'))
def construir(s,n):
    # Lo que parecia azar se ordena: miles de estorninos sobre el agua se recogen, por un instante, en la forma de la llama.
    AZ=.155; k,cc,bg=cielo_oro('belfast_sunset_puresky',.165,comprime=7.0,az=.015,res='8k',tinte=(1.06,.86,.62),sat=1.22,gama=1.30,alto=(.62,.58,.78)); rescoldo(k,cc,bg,AZ,.052)
    s.cycles.adaptive_threshold=.04
    agua(6000,onda=.012,escala=.35,vel=.25,color=(.006,.008,.012))
    aire_=dict(cerca=(.030,.022,.026),lejos=(.17,.095,.052),oro=(.42,.17,.035),az=.06,abre=.25)
    cerro(2600,-2600,2600,95,3.1,700,alto=150,cerca=(.17,.105,.085),lejos=(.33,.19,.095),oro=(.45,.20,.05),az=.06,abre=.25)
    arboleda(760,-560,560,17,5,alto=24,**aire_)
    arboleda(330,-260,-10,11,9,forma=lambda x:min(1,max(0,(-10-x)/75))**.8,alto=26,cerca=(.012,.010,.013),lejos=(.055,.034,.026),oro=(.16,.06,.012),az=AZ,abre=.2)
    # ---- el enjambre
    def radio_b(q): return 12.0*np.interp(q,[0,.05,.13,.25,.38,.52,.66,.80,.91,1],[.10,.46,.82,1.0,.90,.64,.40,.23,.12,.03])
    r=np.random.default_rng(12); D=155.; C=en_az(AZ,D)      # plano del enjambre, a 155 m
    qq=np.linspace(0,1,2000); w=radio_b(qq)**1.55+1.6; S=np.interp((np.arange(N)+.5)/N,np.cumsum(w)/w.sum(),qq); ro=r.random(N)**np.interp(S,[0,.55,1],[.42,.46,.62])*.98; ro=np.where(r.random(N)<.07,ro*r.uniform(1.0,1.7,N),ro)      # mas aves en el borde que en el centro: la llama tiene corazon
    ph=r.uniform(0,6.283,N); wo=r.uniform(.75,1.25,N)*(1-.35*np.minimum(ro,1)); fase=r.uniform(0,6.283,N); ale=r.uniform(5.2,7.4,N); plan=r.random(N)
    chis=np.where((S>.60)&(r.random(N)<.045),r.random(N),-1.); vch=r.uniform(4.5,9.,N); dch=r.normal(size=(N,2))      # las que se sueltan hacia arriba, como chispas
    A=[(-74,8,20),(-56,0,33),(-36,-11,31),(-16,-2,20),(4,12,20),(22,4,31),(41,-10,34),(60,4,25)]        # cinta suelta que cruza el cielo
    M=[(-31,0,13),(-17,-7,11),(-3,0,12),(8,8,18),(8,5,27),(-1,-5,34),(-9,-2,41),(-3,3,47)]              # se enrosca
    B=[(.6,0,4.2),(.4,0,9.5),(-.2,0,16),(-.7,0,22.5),(-.5,0,29),(.6,0,35.5),(2.2,0,42),(5.4,0,48.5)]     # la llama, con la punta vencida por el aire
    L2=[(-5,0,9),(-8.3,0,17),(-10.6,0,24.5),(-11.6,0,31),(-9.8,0,37.5)]; lg=(r.random(N)<.15)&(S>.12)&(chis<0)      # una segunda lengua, mas baja: por ella se lee fuego y no gota
    gr=np.array([noise.noise(Vector((q*7,3.3,1))) for q in np.linspace(0,1,200)]); q2=np.linspace(0,1,200)
    F1=Flujo(3,62,10,.42); F2=Flujo(8,21,14,.9); F3=Flujo(21,7,14,1.6)
    e=lambda a,b,x:(lambda t:.25*t+.75*t*t*t*(t*(6*t-15)+10))(np.clip((x-a)/(b-a),0,1))      # nunca se detiene ni da un tiron
    def eje(q,S_,f):
        """Centro del enjambre: cinta -> rosca -> llama. La cabeza va antes que la cola."""
        t=f/24; m1=e(-44,62,f-14*(1-S_)); m2=e(30,FORMA,f-10*S_); c=(spline(A,q)*(1-m1)[:,None]+spline(M,q)*m1[:,None]); b=spline(B,q); b[:,0]+=(1.5*q**1.6*np.sin(2*np.pi*(.42*t-.75*q)))      # la llama ondula
        z=np.clip((S_-.12)/.88,0,1); d=spline(L2,z); d[:,0]+=1.3*z*np.sin(2*np.pi*(.55*t-.6*z)); b=np.where(lg[:,None],d,b)
        return c*(1-m2)[:,None]+b*m2[:,None],m1,m2
    def pos(f):
        t=f/24; q=S+.013*np.sin(2*np.pi*(2.6*S-.55*t))+.0045*np.sin(2*np.pi*(6.3*S+.8*t+1)); q=np.clip(q,0,1)      # ondas de densidad que recorren la bandada
        c,m1,m2=eje(q,S,f); h=.03; T=eje(np.clip(q+h,0,1),np.clip(S+h,0,1),f)[0]-eje(np.clip(q-h,0,1),np.clip(S-h,0,1),f)[0]; l=np.sqrt(T[:,0]**2+T[:,2]**2+9.); nx,nz=T[:,2]/l,-T[:,0]/l      # la seccion siempre cruza la cinta: donde sube no se estrangula
        pt=np.sin(np.pi*np.clip(q,.03,.97)); ra=np.maximum(6.4+4.2*np.interp(q,q2,gr),5.0)*pt**.5; rm=np.maximum(7.4+3.4*np.interp(q,q2,gr),6.0)*pt**.45
        R=(ra*(1-m1)+rm*m1)*(1-m2)+np.where(lg,4.4*(1-np.clip((S-.12)/.88,0,1))**.8+.35,radio_b(q))*m2; a=ph+wo*t*1.05
        x=R*ro*np.cos(a); y=R*ro*np.sin(a)*1.05; p=c+np.stack([x*nx,y,x*nz*(1-.75*m2)],1)
        k=(1-.84*m2)[:,None]; p=p+F1(p,t)*7.0*k+F2(p,t)*3.4*k+F2(p+9,t)*.9*m2[:,None]*np.interp(q,[0,.4,1],[.4,1.,1.5])[:,None]+F3(p,t)*.55
        dt=np.maximum(0,t-(FORMA-6+chis*26)/24)*(chis>=0); p[:,2]+=vch*dt*dt/(dt+.5); p[:,0]+=(dch[:,0]*1.5+1.8)*dt*dt/(dt+.6)+.6*np.sin(5*dt+fase)*np.minimum(dt,1); p[:,1]+=dch[:,1]*1.2*dt
        p[:,2]=np.maximum(p[:,2],2.2+plan*2); return p+np.array(C)
    # ave: cuerpo ahusado, cola corta y alas triangulares de dos tramos (envergadura 40 cm)
    E=1.12; cu=np.array([(.105,0,0),(.02,.024,0),(.02,-.024,0),(.02,0,.022),(.02,0,-.022),(-.075,.012,0),(-.075,-.012,0),(-.115,.022,0),(-.115,-.022,0)])*E
    ala=np.array([(.050,.018,0),(-.030,.018,0),(.045,.095,0),(-.022,.090,0),(-.012,.205,0)])*E
    nv=len(cu)+10; tri=[(0,1,3),(0,3,2),(0,4,1),(0,2,4),(5,3,1),(6,2,3),(5,6,3),(5,1,4),(6,4,2),(5,4,6),(5,7,8),(5,8,6)]
    for b in(9,14): tri+=[(b,b+1,b+3),(b,b+3,b+2),(b+2,b+3,b+4)]
    ca=(np.array(tri)[None]+np.arange(N)[:,None,None]*nv).reshape(-1,3)
    me=bpy.data.meshes.new('Bandada'); me.vertices.add(N*nv); me.loops.add(ca.size); me.polygons.add(len(ca)); me.loops.foreach_set('vertex_index',ca.ravel()); me.polygons.foreach_set('loop_start',np.arange(0,ca.size,3)); me.polygons.foreach_set('loop_total',np.full(len(ca),3)); me.update()
    o=bpy.data.objects.new('Bandada',me); s.collection.objects.link(o); me.materials.append(mat('Pluma',(.020,.015,.014),.55)); me.attributes.new('velocity','FLOAT_VECTOR','POINT'); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5      # estela de cine: cada ave deja su medio cuadro de recorrido
    def cuadro(f):
        p=pos(f); v0=(pos(f+.5)-pos(f-.5))*24; v=v0+np.array([1.5,0,0]); vn=v/np.maximum(np.linalg.norm(v,axis=1),1e-6)[:,None]; ac=(pos(f+2)-2*p+pos(f-2))*144
        up=np.array([0,0,9.8])+ac*.8; la=np.cross(up,vn); la/=np.maximum(np.linalg.norm(la,axis=1),1e-6)[:,None]; zz=np.cross(vn,la); t=f/24
        plane=np.clip(np.sin(t*1.3*2+fase*3)*2.2-.6,0,1); fl=np.sin(2*np.pi*ale*t+fase)*(1-plane)*.95+.10; f2=fl+np.sin(2*np.pi*ale*t+fase-.9)*(1-plane)*.55
        W=np.zeros((N,nv,3),np.float32); g=lambda L:vn[:,None,:]*L[...,0:1]+la[:,None,:]*L[...,1:2]+zz[:,None,:]*L[...,2:3]
        W[:,:9]=g(np.broadcast_to(cu,(N,9,3)))
        for b,sg in((9,1),(14,-1)):
            L=np.zeros((N,5,3)); L[...,0]=ala[:,0]; d=ala[:,1]-ala[0,1]; d1=np.minimum(d,.080*E); d2=d-d1; L[...,1]=sg*(ala[0,1]+d1*np.cos(fl)[:,None]+d2*np.cos(f2)[:,None]); L[...,2]=d1*np.sin(fl)[:,None]+d2*np.sin(f2)[:,None]; W[:,b:b+5]=g(L)
        me.vertices.foreach_set('co',(W+p[:,None,:]).astype(np.float32).ravel()); me.attributes['velocity'].data.foreach_set('vector',np.repeat(v0,nv,0).astype(np.float32).ravel()); me.update()
    visto=[0]
    def h(esc,dep=None):      # el obturador pide instantes entre cuadros: la bandada solo se rehace cuando cambia el cuadro
        f=int(round(esc.frame_current+esc.frame_subframe))
        if f!=visto[0]: visto[0]=f; cuadro(f)
    bpy.app.handlers.frame_change_pre.append(h); h(s)
    ne=mat('JuncoNoche',(.010,.008,.008),.8); juncos((-1.75,3.6,0),46,.50,(.7,1.75),3,ne); juncos((-2.6,4.6,0),40,.6,(.7,1.6),8,ne); juncos((2.55,4.4,0),24,.42,(.5,1.15),5,ne)
    halo(.16,.55,1.0)
    c=camara((0,-1,1.25),(0,100,16),33,foco=60.,f=2.2)
    recorrido(c,[(1,(-.35,-1,1.25),(3,100,15.0)),(n,(.10,.25,1.32),(4.5,100,14.5))],.004,foco=False)      # baja un poco: abajo tambien arde la llama
