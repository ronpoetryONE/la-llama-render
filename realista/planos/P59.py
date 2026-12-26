from nucleo import *
from origen import *
from bloqueg import nodos
from halo import halo
AJUSTES=dict(muestras=48,paso=2)
PRENDE=64        # «soy un hijo»: la llama grande se inclina y la pequena nace
SONIDOS=[(PRENDE,'v2_fosforo',.10),(PRENDE+14,'v2_llamas',.07,'largo')]
def cera(nombre,color,brillo_z):
    """Cera de abeja: translucida, mas encendida cerca de la llama, con vetas y polvo."""
    M=mat(nombre,color,.42,sss=1.0,radio=(1.,.42,.14),sesc=.012); N,K,mt,mz,ruido=nodos(M); b=N.nodes['Principled BSDF']; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    r=ruido(tc,60,5,.6); K(mz(color,tuple(x*y for x,y in zip(color,(.80,.66,.45))),mt('MULTIPLY',mt('SUBTRACT',r,.42),2.2,sat=True)),b.inputs['Base Color'])
    K(mt('ADD',.30,mt('MULTIPLY',ruido(tc,180,3),.35)),b.inputs['Roughness']); bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.0009; K(mt('ADD',ruido(tc,45,4,estira=(1,1,.35)),mt('MULTIPLY',ruido(tc,420,3),.22)),bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal']); return M,b,N,K,mt,mz
def vela(loc,r,h,sem,m,usada=1.0):
    """Vela con cuenco derretido, borde irregular, chorreras y pabilo curvo. Devuelve la punta del pabilo."""
    V=[];C=[]; seg=120; per=[]
    per=[(r*1.02,0),(r,.004)]+[(r,h*i/26) for i in range(1,27)]+[(r*.985,h+.0010),(r*.95,h+.0016),(r*.90,h+.0010),(r*.80,h-.0016*usada),(r*.60,h-.0040*usada),(r*.36,h-.0052*usada),(r*.14,h-.0056*usada),(.0002,h-.0057*usada)]
    R=random.Random(sem); cho=[(R.uniform(0,6.283),R.uniform(.10,.17),R.uniform(.25,.85)*h,R.uniform(.0016,.0030)) for _ in range(5)]
    for i in range(seg):
        a=6.2832*i/seg; ca,sa=math.cos(a),math.sin(a); ond=.0030*noise.noise(Vector((ca*1.3,sa*1.3,sem)))+.0012*noise.noise(Vector((ca*4,sa*4,sem+5)))
        for j,(q,z) in enumerate(per):
            t=max(0,min(1,(z-h*.75)/(h*.25))); zz=z+ond*t*usada; rr=q
            if j>2 and q>r*.9:
                rr+=.0011*noise.noise(Vector((ca*1.6,sa*1.6,z*22+sem)))+.0005*noise.noise(Vector((ca*6,sa*6,z*60)))
                for a0,an,lar,gr in cho:
                    d=(a-a0+math.pi)%6.2832-math.pi; z0=h-lar; f=math.exp(-(d/an)**2)
                    if z>z0-.004: rr+=gr*f*(1+.9*math.exp(-((z-z0)/.006)**2))*min(1,(z-z0+.004)/.006)
            V.append((rr*ca,rr*sa,zz))
    k=len(per)
    for i in range(seg):
        j=(i+1)%seg
        for q in range(k-1): C.append((i*k+q,j*k+q,j*k+q+1,i*k+q+1))
    o=malla('Vela',V,C,m,True); o.location=loc; w=o.modifiers.new('W','WELD'); w.merge_threshold=1e-5
    cv=bpy.data.curves.new('Pabilo','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.00085; cv.bevel_resolution=3; cv.use_fill_caps=True; sp=cv.splines.new('POLY'); sp.points.add(9); al=.0125*min(1.,.6+r*12); ix=R.uniform(-.0012,.0012)
    for i,p in enumerate(sp.points): t=i/9; p.co=(ix*t*t*1.6,.0006*math.sin(t*3),h-.0065*usada+al*t,1); p.radius=1-.35*t
    M=mat('Pabilo',(.012,.009,.008),.9); cv.materials.append(M); po=bpy.data.objects.new('Pabilo',cv); bpy.context.scene.collection.objects.link(po); po.location=loc
    # brasa en la punta
    return Vector(loc)+Vector((ix*1.6,0,h-.0065*usada+al))
def construir(s,n):
    # Una llama grande y serena, y una vela pequena que nunca ardio. Un soplo inclina a la grande; la pequena recibe el fuego; detras, el sol.
    AZ=.0; k,c,bg=cielo_oro('industrial_sunset_02_puresky',.16,az=.9,res='4k',tinte=(1.,.66,.42),comprime=8.,gama=1.2,sat=1.15,alto=(.16,.24,.55),alto_r=(.0,.16),luz_f=.7)
    alt=lambda f: mezcla(-.010,.034,suave(f/(n+6)))
    sol(k,c,alt,.035,radio=.0125,fuerza=16,aura=3.0,color=(1.,.44,.11))
    s.cycles.adaptive_threshold=.025
    # repisa de piedra gastada junto al agua
    pi=pbr('rock_ground_02','2k',2.2,1.0,tinte=(.42,.36,.33),rug=.8); V=[];C=[]; nx,ny=150,70
    for j in range(ny+1):
        for i in range(nx+1):
            x=(i/nx-.5)*1.5; y=-.42+.80*j/ny; z=.006*noise.noise(Vector((x*5,y*5,1)))+.0022*noise.noise(Vector((x*19,y*19,2))); z-=max(0,(y-.24+.03*noise.noise(Vector((x*4,1,3)))))**1.5*3.2
            q=min(1,max(0,(math.hypot(x+.062,y)-.045)/.05)); q2=min(1,max(0,(math.hypot(x-.045,y+.012)-.025)/.04)); z*=min(q,q2); V.append((x,y,z))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; C.append((a,a+1,a+nx+2,a+nx+1))
    malla('Repisa',V,C,pi,True)
    agua(3000,loc=(0,0,-6),onda=.02,escala=.4,vel=.4,color=(.010,.009,.010))
    cerro(1500,-1500,1500,70,4.2,520,alto=70,cerca=(.050,.030,.032),lejos=(.16,.075,.040),oro=(.30,.10,.02),az=.035,abre=.22)
    GX,PX=-.062,.045; m1=cera('CeraGrande',(.80,.52,.22),.0)[0]; m2=cera('CeraPequena',(.86,.66,.38),.0)[0]
    pg=vela((GX,0,0),.031,.118,3,m1); pp=vela((PX,-.012,0),.0135,.112,8,m2,usada=.35)
    # la llama grande: se inclina hacia la pequena, la toca y se endereza
    HG=.058; HP=.034; vi=[(1,0),(22,.02),(PRENDE-10,1.75),(PRENDE+4,1.80),(PRENDE+34,.0),(n,0)]
    G,LG=llama(tuple(pg-Vector((0,0,.004))),HG,3.6,semilla=1,viento=vi,brillo=.62)
    for v in G.data.vertices: v.co.x=v.co.x*1.0+(.062 if v.co.x>0 else 0)       # el dominio alcanza a la vecina
    Q,LP=llama(tuple(pp-Vector((0,0,.004))),HP,1.9,semilla=6,encendida=[(1,0),(PRENDE-1,0),(PRENDE+5,.40),(PRENDE+12,.62),(PRENDE+20,.50),(PRENDE+44,1),(n,1)],viento=[(1,.5),(PRENDE,.6),(PRENDE+30,.0),(n,0)],brillo=.62)
    for L,r in((LG,.007),(LP,.005)): L.data.shadow_soft_size=r
    luz('AREA',(.5,-.9,.6),.55,(0,0,.08),.5,(.45,.60,1.0))
    S=luz('SUN',(0,5,1),0,(0,0,0),.03,(1.,.45,.16)); S.rotation_euler=Vector((-.035,-1,-.10)).to_track_quat('-Z','Y').to_euler(); anima(S.data,'energy',[(1,.5),(n,3.2)])
    halo(.34,.6,1.0)
    cam=camara((0,-.62,.14),(0,0,.14),85,foco=(0,-.008,.13),f=2.4)
    recorrido(cam,[(1,(-.012,-.60,.150),(.004,0,.1405)),(n,(.010,-.655,.142),(-.002,0,.1415))],.0008)
