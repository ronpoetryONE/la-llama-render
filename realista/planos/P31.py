from nucleo import *
from granos import *
from oficina import torno
AJUSTES=dict(muestras=32,paso=1)
# Inteligencia que actua (la llama) y elemento que recibe la accion (polvo y arcilla).
# La llama se inclina hacia el polvo; el polvo despierta, se levanta, gira... y toma la forma de la llama.
CX,CY=.088,-.02                                   # centro del monton
def alto(x,y):
    r=np.hypot(x-CX,(y-CY)*1.12); return np.maximum(0,.050-.40*np.sqrt(r*r+.0009)+.006)+.004*np.exp(-(r/.16)**2)
def construir(s,n):
    r=np.random.default_rng(9)
    plano(3,(0,.5,0),pbr('dark_wooden_planks','2k',.8,.9,tinte=(.30,.235,.20)))
    ENC=[(1,.62),(100,.62),(165,1),(n,1)]; VIE=[(1,0),(105,0),(158,1),(n,.7)]
    P,F,Lz=lampara((-.205,.05,0),energia=5.5,rot=1.25,semilla=5,encendida=ENC,viento=VIE,brillo=1.3)
    luz('AREA',(.62,.75,.42),7,(CX,CY,.08),.22,FRIO)
    k=luz('AREA',(-.30,.30,.20),0,(CX,CY,.09),.07,(1,.56,.24)); k.visible_glossy=False; anima(k.data,'energy',[(1,1.2),(105,1.6),(175,11),(n,12)])
    # monton: superficie base y granos sueltos encima
    ar=mat('Arcilla',(.34,.17,.085),.95); m=150; V=[];C=[]
    for j in range(m+1):
        for i in range(m+1): x,y=CX+(i/m-.5)*.36,CY+(j/m-.5)*.36; V.append((x,y,float(alto(np.array(x),np.array(y)))+.0022*noise.noise(Vector((x*45,y*45,1)))-.0014-.035*max(0,math.hypot(x-CX,y-CY)-.085)/.05))
    for j in range(m): C+=[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for i in range(m)]
    malla('Monton',V,C,ar,True)
    pal=((.30,.135,.060),(.46,.25,.13),(.58,.36,.20),(.72,.52,.33)); ma=mat_arena('Polvo',pal,.85,.2)
    N=110000; R=.128*r.random(N)**.62; a=r.random(N)*6.283; x=CX+R*np.cos(a)*(1+.12*np.sin(3*a)); y=CY+R*np.sin(a)*(1+.10*np.cos(2*a+1)); lej=r.random(N)<.05; x[lej]=CX+r.normal(0,.13,lej.sum()); y[lej]=CY+r.normal(0,.11,lej.sum())
    rad=np.clip(r.lognormal(np.log(.00040),.42,N),.00016,.0019); z=alto(x,y)+np.array([.0022*noise.noise(Vector((p*45,q*45,1))) for p,q in zip(x,y)])+rad*.4; z=np.maximum(z,rad); q0=np.column_stack((x,y,z)); o=nube('Suelto',rad,ma,lambda f:q0); tono(o,r.random(N))
    # la vasija de barro, volcada: de ella salio el polvo
    v=modelo('planter_pot_clay','2k'); bpy.context.view_layer.update(); P0=[o.matrix_world@Vector(q) for o in mallas(v) for q in o.bound_box]; hz=max(q.z for q in P0); rx=max(q.x for q in P0); e=.135/hz
    v.scale=(e,)*3; v.rotation_mode='XYZ'; v.rotation_euler=(0,math.radians(-97),math.radians(34)); v.location=(.283,.165,rx*e*.86)
    # el polvo que despierta: del monton a una columna que gira con perfil de llama
    M=80000; H=.150; R=.105*r.random(M)**.6; a=r.random(M)*6.283; px=CX+R*np.cos(a); py=CY+R*np.sin(a); pz=alto(px,py)+.0004; ra=np.clip(r.lognormal(np.log(.00019),.40,M),.00010,.0009)
    h0=r.beta(1.10,1.75,M)*1.12; capa=np.where(r.random(M)<.80,r.normal(.92,.08,M),r.random(M)**.5); brazo=r.integers(0,3,M)*2.094+r.normal(0,.17,M)*(1+1.6*(r.random(M)<.18))+.16*np.sin(h0*19); giro=r.normal(1,.012,M)
    ini=126+46*np.clip((px-CX)/.115*.5+.5,0,1)*.8+r.gamma(2,8,M); dur=r.uniform(38,70,M); fz=r.random((M,3))*6.28
    perfil=lambda u: np.interp(u,[0,.08,.20,.34,.52,.72,.90,1.05,1.25],[.26,.50,.82,1.0,.88,.58,.34,.17,.05])*.046
    def pos(f):
        t=np.clip((f-ini)/dur,0,1); e=t*t*(3-2*t); u=np.clip(h0*(.55+.45*e)+.05*np.sin(f*.035+fz[:,0]),0,1.30); w=max(0,f-120)/24*np.ones(M)
        an=brazo+u*5.2+w*giro*(2.5-1.0*u); rr=perfil(u)*capa*(1+.35*(1-e)); osc=.024*np.sin(f*.055+u*3.4)*u**1.6; oy=.014*np.sin(f*.047+u*2.8+1)*u**1.6
        cx=CX+rr*np.cos(an)+osc; cy=CY+rr*np.sin(an)+oy; cz=.030+u*H
        sub=np.clip(e*1.35,0,1); lat=e**1.6; X=px+(cx-px)*lat; Y=py+(cy-py)*lat; Z=pz+(cz-pz)*sub**1.3
        tb=.007*np.sin(np.pi*np.clip(t,0,1))+.0022*t; X=X+tb*np.sin(f*.05+fz[:,1]+Z*40); Y=Y+tb*np.cos(f*.045+fz[:,2]+Z*37); Z=Z+tb*.6*np.sin(f*.06+fz[:,0])
        return np.column_stack((X,Y,np.maximum(Z,pz*(1-t)+ra)))
    mb=mat_arena('PolvoVivo',((.50,.27,.13),(.66,.42,.23),(.80,.60,.38),(.92,.78,.56)),.7,.3); K=mb.node_tree; B=K.nodes['Principled BSDF']; tl=K.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(1,.66,.36,1); mx=K.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.22; K.links.new(B.outputs[0],mx.inputs[1]); K.links.new(tl.outputs[0],mx.inputs[2]); K.links.new(mx.outputs[0],K.nodes['Material Output'].inputs[0])
    o=nube('Vivo',ra,mb,pos); tono(o,r.random(M))
    c=camara((.0,-.80,.17),(.0,0,.12),50,foco=(.05,.0,.1),f=3.2)
    recorrido(c,[(1,(-.045,-.90,.140),(-.022,.0,.100)),(n,(.040,-.84,.155),(-.012,.0,.112))],.0012)
