from nucleo import *
from granos import *
from oficina import torno
AJUSTES=dict(muestras=40,paso=1)
# Inteligencia que actua (la llama) y elemento que recibe la accion (polvo y arcilla).
# La llama se inclina hacia el polvo; el polvo despierta, se levanta, gira... y toma la forma de la llama.
CX,CY=.150,-.02                                   # centro del monton
def alto(x,y):
    r=np.hypot(x-CX,(y-CY)*1.12); return np.maximum(0,.050-.40*np.sqrt(r*r+.0009)+.006)+.004*np.exp(-(r/.16)**2)
def cascote(m,a0,a1,z0,z1,R,sem,loc,rot):
    """Pedazo de vasija rota: pared curva, gruesa, de borde irregular."""
    V=[];C=[];nu,nv=40,28
    for j in range(nv+1):
        for i in range(nu+1):
            u,v=i/nu*2-1,j/nv*2-1; k=1/max(1,max(abs(u),abs(v))) ; b=max(abs(u),abs(v)); s=1-.42*b**3*(.35+noise.noise(Vector((u*2.6,v*2.6,sem)))+.10*noise.noise(Vector((u*7,v*7,sem+3)))); a=(a0+a1)/2+(a1-a0)/2*u*s; z=(z0+z1)/2+(z1-z0)/2*v*s; r=R*(1+.10*math.sin(z*18)); V.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(nv): C+=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for i in range(nu)]
    o=malla('Cascote',V,C,m,True); q=o.modifiers.new('G','SOLIDIFY'); q.thickness=.0065; q=o.modifiers.new('B','BEVEL'); q.width=.0009; q.segments=2; q.limit_method='ANGLE'
    c=sum((Vector(p) for p in V),Vector())/len(V)
    for v in o.data.vertices: v.co-=c
    o.location=loc; o.rotation_euler=rot; return o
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
    g=pbr('planter_pot','1k') if False else mat('Barro',(.36,.15,.075),.88); T=g.node_tree; t=T.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=60; t.inputs['Detail'].default_value=9; b=T.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.6; b.inputs['Distance'].default_value=.0015; T.links.new(t.outputs[0],b.inputs['Height']); T.links.new(b.outputs[0],T.nodes['Principled BSDF'].inputs['Normal']); cr=T.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[0].color=(.22,.085,.042,1); cr.color_ramp.elements[1].position=.7; cr.color_ramp.elements[1].color=(.50,.25,.14,1); T.links.new(t.outputs[0],cr.inputs[0]); T.links.new(cr.outputs[0],T.nodes['Principled BSDF'].inputs['Base Color'])
    cascote(g,-.55,.55,-.05,.05,.085,1,(CX+.098,CY+.030,.036),(1.05,.30,.5)); cascote(g,-.40,.45,-.035,.04,.085,4,(CX-.115,CY+.060,.013),(1.42,.10,2.4)); cascote(g,-.3,.3,-.03,.025,.085,8,(CX+.055,CY-.105,.010),(1.50,.1,-.7))
    # el polvo que despierta: del monton a una columna que gira con perfil de llama
    M=80000; H=.168; R=.105*r.random(M)**.6; a=r.random(M)*6.283; px=CX+R*np.cos(a); py=CY+R*np.sin(a); pz=alto(px,py)+.0004; ra=np.clip(r.lognormal(np.log(.00019),.40,M),.00010,.0009)
    h0=r.beta(1.15,1.45,M); capa=np.where(r.random(M)<.86,r.normal(.93,.07,M),r.random(M)**.5); brazo=r.integers(0,3,M)*2.094+r.normal(0,.17,M)*(1+1.6*(r.random(M)<.18))+.16*np.sin(h0*19); giro=r.normal(1,.012,M)
    ini=126+46*np.clip((px-CX)/.115*.5+.5,0,1)*.8+r.gamma(2,8,M); dur=r.uniform(38,70,M); fz=r.random((M,3))*6.28
    perfil=lambda u: np.interp(u,[0,.08,.20,.34,.52,.72,.88,1.0],[.30,.55,.86,1.0,.80,.46,.20,.0])*.050
    def pos(f):
        t=np.clip((f-ini)/dur,0,1); e=t*t*(3-2*t); u=np.clip(h0*(.55+.45*e)+.05*np.sin(f*.035+fz[:,0]),0,1); w=np.maximum(0,f-ini)/24
        an=brazo+u*5.2+w*giro*(2.5-1.0*u); rr=perfil(u)*capa*(1+.35*(1-e)); osc=.014*np.sin(f*.055+u*3)*u**1.5
        cx=CX+rr*np.cos(an)+osc; cy=CY+rr*np.sin(an); cz=.030+u*H
        sub=np.clip(e*1.35,0,1); lat=e**1.6; X=px+(cx-px)*lat; Y=py+(cy-py)*lat; Z=pz+(cz-pz)*sub**1.3
        tb=.007*np.sin(np.pi*np.clip(t,0,1))+.0022*t; X=X+tb*np.sin(f*.05+fz[:,1]+Z*40); Y=Y+tb*np.cos(f*.045+fz[:,2]+Z*37); Z=Z+tb*.6*np.sin(f*.06+fz[:,0])
        return np.column_stack((X,Y,np.maximum(Z,pz*(1-t)+ra)))
    mb=mat_arena('PolvoVivo',((.50,.27,.13),(.66,.42,.23),(.80,.60,.38),(.92,.78,.56)),.7,.3); K=mb.node_tree; B=K.nodes['Principled BSDF']; tl=K.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(1,.66,.36,1); mx=K.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.22; K.links.new(B.outputs[0],mx.inputs[1]); K.links.new(tl.outputs[0],mx.inputs[2]); K.links.new(mx.outputs[0],K.nodes['Material Output'].inputs[0])
    o=nube('Vivo',ra,mb,pos); tono(o,r.random(M))
    c=camara((.0,-.80,.17),(.0,0,.12),50,foco=(.05,.0,.1),f=3.2)
    recorrido(c,[(1,(-.045,-.90,.140),(-.022,.0,.100)),(n,(.040,-.84,.155),(-.012,.0,.112))],.0012)
