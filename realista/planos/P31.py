from nucleo import *
from granos import *
from oficina import torno
CAE,SUBE=98,112                                   # cuadro en que se corta el hilo de polvo y cuadro en que el polvo despierta
AJUSTES=dict(muestras=32,paso=1)
SONIDOS=[(1,'v2_arena',.10,'largo'),(40,'v2_arena',.07,'largo'),(SUBE,'v2_respiro',.10,'largo')]
# Inteligencia que actua (la llama) y elemento que recibe la accion (el polvo).
# Primero el polvo solo cae: un hilo se derrama de la vasija y se amontona. Se agota. La llama se inclina hacia el, y el mismo polvo sube, gira y arde con su forma.
CX,CY=.092,-.02                                   # centro del monton
def alto(x,y):
    r=np.hypot(x-CX,(y-CY)*1.12); return np.maximum(0,.050-.40*np.sqrt(r*r+.0009)+.006)+.004*np.exp(-(r/.16)**2)
def crece(f): return .80+.20*suave(.5+.5*(f+20)/(CAE+25)) if f<CAE else 1.0
def construir(s,n):
    r=np.random.default_rng(9)
    plano(3,(0,.5,0),pbr('dark_wooden_planks','2k',.8,.9,tinte=(.30,.235,.20)))
    ENC=[(1,.62),(92,.62),(160,1),(n,1)]; VIE=[(1,0),(96,0),(150,1),(n,.7)]
    P,F,Lz=lampara((-.205,.05,0),energia=5.5,rot=1.25,semilla=5,encendida=ENC,viento=VIE,brillo=1.3)
    luz('AREA',(.21,.85,.42),9.5,(CX,CY,.08),.22,FRIO)
    k=luz('AREA',(-.30,.22,.22),0,(CX,CY,.10),.07,(1,.56,.24)); k.visible_glossy=False; anima(k.data,'energy',[(1,6.5),(88,5.0),(112,3.2),(175,7.2),(n,8)])
    vivo=luz('POINT',(CX,CY,.095),0,tam=.016,color=(1,.50,.18)); vivo.visible_camera=False; vivo.visible_glossy=False; anima(vivo.data,'energy',[(1,0),(150,0),(215,.07),(n,.09)])      # el polvo, al tomar la forma, guarda algo de su lumbre
    # monton: superficie base y granos sueltos encima
    ar=mat('Arcilla',(.34,.17,.085),.95); m=150; V=[];C=[]
    for j in range(m+1):
        for i in range(m+1): x,y=CX+(i/m-.5)*.36,CY+(j/m-.5)*.36; V.append((x,y,float(alto(np.array(x),np.array(y)))+.0022*noise.noise(Vector((x*45,y*45,1)))-.0014-.035*max(0,math.hypot(x-CX,y-CY)-.085)/.05))
    for j in range(m): C+=[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for i in range(m)]
    mo=malla('Monton',V,C,ar,True)
    for f in range(1,CAE+2): mo.scale[2]=crece(f); mo.keyframe_insert('scale',index=2,frame=f)
    pal=((.30,.135,.060),(.46,.25,.13),(.58,.36,.20),(.72,.52,.33)); ma=mat_arena('Polvo',pal,.85,.2)
    N=110000; R=.128*r.random(N)**.62; a=r.random(N)*6.283; x=CX+R*np.cos(a)*(1+.12*np.sin(3*a)); y=CY+R*np.sin(a)*(1+.10*np.cos(2*a+1)); lej=r.random(N)<.05; x[lej]=CX+r.normal(0,.13,lej.sum()); y[lej]=CY+r.normal(0,.11,lej.sum())
    rad=np.clip(r.lognormal(np.log(.00040),.42,N),.00016,.0019); z=alto(x,y)+np.array([.0022*noise.noise(Vector((p*45,q*45,1))) for p,q in zip(x,y)]); q0=np.column_stack((x,y,np.maximum(z+rad*.4,rad)))
    def suelto(f): q=q0.copy(); q[:,2]=np.maximum(z*crece(f)+rad*.4,rad); return q
    o=nube('Suelto',rad,ma,suelto); tono(o,r.random(N))
    # la vasija, acostada sobre un taco de madera viejo, con la boca volada: de ella se derrama el polvo
    ALZ=.104; d=Vector((-.86,-.51,0)).normalized(); lat=Vector((-d.y,d.x,0)); labio=Vector((.158,.034,ALZ+.004)); e=.44; med=math.atan((.128-.080)/.222)
    v=modelo('planter_pot_clay','2k'); ej=(d*math.cos(med)+Vector((0,0,math.sin(med)))); v.scale=(e,)*3; v.rotation_mode='QUATERNION'; v.rotation_quaternion=ej.to_track_quat('Z','Y'); bpy.context.view_layer.update()
    pts=[o.matrix_world@w.co for o in mallas(v) for w in o.data.vertices]; b=max(pts,key=lambda p:p.dot(d)-3*p.z); v.location=Vector((labio.x-b.x,labio.y-b.y,ALZ+.0005-min(p.z for p in pts)))
    t=caja((.105,.110,ALZ),tuple(labio-d*.092)[:2]+(ALZ/2,),pbr('wood_table_worn','2k',2.2,1.2,tinte=(.34,.30,.27)),.004); t.rotation_euler=(0,0,math.atan2(d.y,d.x)+.10)
    # el polvo que queda dentro, en su talud
    V=[];C=[];U=22; RB=.128*e-.007
    def cama(l,u): h=.003+.44*l; w=math.sqrt(max(1e-8,RB*RB-(RB-min(h,RB))**2))*.97; return labio-d*l+lat*(w*u)+Vector((0,0,h-.004-.0015*abs(u)**2+.0012*noise.noise(Vector((l*90,u*3,4)))))
    for j in range(U+1): V+=[tuple(cama(.004+.072*j/U,i/U*2-1)) for i in range(U+1)]
    C=[(j*(U+1)+i,j*(U+1)+i+1,(j+1)*(U+1)+i+1,(j+1)*(U+1)+i) for j in range(U) for i in range(U)]; malla('Resto',V,C,ar,True)
    Q=9000; l=r.random(Q)**1.2*.072+.003; u=r.uniform(-1,1,Q)*.97; qd=np.array([cama(a_,b_) for a_,b_ in zip(l,u)]); rq=np.clip(r.lognormal(np.log(.00042),.4,Q),.0002,.0015); qd[:,2]+=rq*.5; o=nube('Dentro',rq,ma,lambda f:qd); tono(o,r.random(Q))
    # el hilo que cae: cada grano rueda hasta el borde, cae y resbala por la ladera
    J=64000; te=np.sort(-26+(CAE+26)*r.random(J)**.86); an=r.normal(0,1,J); fin=np.clip((CAE+6-te)/60,.15,1); off=an*.0032*fin+.0016*np.sin(te*.21); vel=.200*r.uniform(.80,1.2,J); G=3.4; rj=np.clip(r.lognormal(np.log(.00036),.42,J),.00016,.0012); L0=np.array(labio); D,T=np.array(d),np.array(lat); vz=r.normal(0,.02,J); vl=r.normal(0,.012,J)
    xl=L0[0]+D[0]*vel*.17+T[0]*off; yl=L0[1]+D[1]*vel*.17+T[1]*off; hz=np.maximum(.004,L0[2]-alto(xl,yl)*.92); tc=np.sqrt(2*hz/G); ax=L0[0]+D[0]*vel*tc+T[0]*(off+vl*tc); ay=L0[1]+D[1]*vel*tc+T[1]*(off+vl*tc)
    ra_=np.stack((ax-CX,ay-CY),1)+r.normal(0,.016,(J,2)); ra_/=np.hypot(ra_[:,0],ra_[:,1])[:,None]+1e-6; des=.006+.055*r.random(J)**1.8; bo=r.random(J)
    def hilo(f):
        s_=(f-te)/24; q=np.empty((J,3)); a_=s_<0; l_=np.clip(-s_*.030,0,.05); q[:,0]=L0[0]-D[0]*l_+T[0]*off*(1+l_*14); q[:,1]=L0[1]-D[1]*l_+T[1]*off*(1+l_*14); q[:,2]=L0[2]+.44*l_
        c_=(s_>=0)&(s_<tc); q[c_,0]=(L0[0]+D[0]*vel*s_+T[0]*(off+vl*s_))[c_]; q[c_,1]=(L0[1]+D[1]*vel*s_+T[1]*(off+vl*s_))[c_]; q[c_,2]=(L0[2]-.5*G*s_*s_)[c_]
        p_=s_>=tc; w=(s_-tc)*24; k_=des*(1-np.exp(-np.maximum(w,0)/8)); X=ax+ra_[:,0]*k_; Y=ay+ra_[:,1]*k_; Z=alto(X,Y)*crece(f)+rj*.6+.007*bo**3*np.abs(np.sin(np.maximum(w,0)*.55))*np.exp(-np.maximum(w,0)/5); q[p_,0]=X[p_]; q[p_,1]=Y[p_]; q[p_,2]=Z[p_]
        return q,np.where(-s_*24>34,1e-6,rj)
    o=nube('Hilo',rj,ma,hilo); tono(o,r.random(J))
    # el polvo que despierta: el monton lo suelta en espiral, sube como sube el fuego y vuelve a nacer abajo, sin parar
    M=105000; H=.152; R=.100*r.random(M)**.55; a=r.random(M)*6.283; px=CX+R*np.cos(a); py=CY+R*np.sin(a); pz=alto(px,py)+.0004; ra=np.clip(r.lognormal(np.log(.000185),.48,M),.00008,.0011)
    ini=SUBE-4+86*r.beta(1.15,1.9,M)+10*np.clip((px-CX)/.1,-1,1); spd=.50*r.uniform(.82,1.20,M); nuc=np.where(r.random(M)<.42,r.normal(.93,.07,M),r.random(M)**.55); fz=r.random((M,3))*6.28; brazo=np.round(a/2.094)*2.094; aa=a+(brazo-a)*np.where(r.random(M)<.6,.72,.1)
    perfil=lambda u: np.interp(u,[0,.07,.18,.32,.48,.66,.82,.93,1.0],[.30,.56,.86,1.0,.90,.63,.35,.16,.05])*.0385
    def pos(f):
        t=np.maximum(0,f-ini)/24; U_=spd*t; ci=np.floor(U_); u=U_-ci; vivos=f>ini; hu=u**1.12
        lat_=np.clip(u/.24,0,1); lat_=lat_*lat_*(3-2*lat_); w=f/24
        an=aa+ci*1.9+u*6.2+w*.9; rr=perfil(hu)*nuc*(1+.13*np.sin(w*5.2-hu*8+an)+.07*np.sin(w*8.3-hu*15+2*an))
        cx=CX+rr*np.cos(an)+(.0125*np.sin(w*3.6-hu*4.4)+.006*np.sin(w*6.9-hu*9))*hu**1.5; cy=CY+rr*np.sin(an)*.92+.009*np.sin(w*3.1-hu*4+1)*hu**1.5
        X=px+(cx-px)*lat_; Y=py+(cy-py)*lat_; Z=pz*(1-lat_)+.034*lat_+hu*H*(1+.05*math.sin(w*4.1)+.03*math.sin(w*7.3))
        tb=.0010+.0046*hu*r2; X=X+tb*np.sin(w*4+fz[:,1]+Z*70); Y=Y+tb*np.cos(w*3.7+fz[:,2]+Z*66); Z=Z+tb*np.sin(w*4.4+fz[:,0]); esc=np.clip((1.0-u)/.16,0,1)*np.where(ci>0,np.clip(u/.10,0,1),1)
        X=np.where(vivos,X,px); Y=np.where(vivos,Y,py); Z=np.where(vivos,Z,pz); return np.column_stack((X,Y,Z)),np.maximum(1e-6,ra*np.where(vivos,esc,1))
    r2=r.random(M)**2*1.6+.15
    mb=mat_arena('PolvoVivo',((.30,.145,.065),(.48,.27,.135),(.66,.44,.25),(.86,.68,.46)),.7,.3); K=mb.node_tree; B=K.nodes['Principled BSDF']; tl=K.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(1,.66,.36,1); mx=K.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.30; K.links.new(B.outputs[0],mx.inputs[1]); K.links.new(tl.outputs[0],mx.inputs[2]); K.links.new(mx.outputs[0],K.nodes['Material Output'].inputs[0])
    o=nube('Vivo',ra,mb,pos); tono(o,r.random(M))
    c=camara((.0,-.80,.17),(.0,0,.12),50,foco=(.06,.0,.1),f=3.2)
    recorrido(c,[(1,(-.045,-.90,.140),(-.018,.0,.103)),(n,(.040,-.82,.155),(-.004,.0,.113))],.0012)
