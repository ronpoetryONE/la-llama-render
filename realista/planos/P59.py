from nucleo import *
from origen import *
from bloqueg import nodos
from halo import halo
AJUSTES=dict(muestras=48,paso=2)
PRENDE=64        # «soy un hijo»: la llama grande se inclina y la pequena nace
SONIDOS=[(PRENDE,'v2_fosforo',.10),(PRENDE+14,'v2_llamas',.07,'largo')]
def cera(nombre,color,brillo_z):
    """Cera de abeja: translucida, mas encendida cerca de la llama, con vetas y polvo."""
    M=mat(nombre,color,.42,sss=1.0,radio=(1.,.74,.42),sesc=.006); N,K,mt,mz,ruido=nodos(M); b=N.nodes['Principled BSDF']; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    r=ruido(tc,60,5,.6); K(mz(color,tuple(x*y for x,y in zip(color,(.80,.66,.45))),mt('MULTIPLY',mt('SUBTRACT',r,.42),2.2,sat=True)),b.inputs['Base Color'])
    K(mt('ADD',.30,mt('MULTIPLY',ruido(tc,180,3),.35)),b.inputs['Roughness']); bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.0009; K(mt('ADD',ruido(tc,45,4,estira=(1,1,.35)),mt('MULTIPLY',ruido(tc,420,3),.22)),bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal']); return M,b,N,K,mt,mz
def vela(loc,r,h,sem,m,usada=1.0):
    """Vela con cuenco derretido, borde irregular, chorreras y pabilo curvo. Devuelve la punta del pabilo."""
    V=[];C=[]; seg=120; per=[]
    per=[(r*1.02,0),(r,.004)]+[(r,h*i/26) for i in range(1,27)]+[(r*.985,h+.0010),(r*.95,h+.0016),(r*.90,h+.0010),(r*.80,h-.0016*usada),(r*.60,h-.0040*usada),(r*.36,h-.0052*usada),(r*.14,h-.0056*usada),(.0002,h-.0057*usada)]
    R=random.Random(sem); cho=[(R.uniform(0,6.283),R.uniform(.10,.17),R.uniform(.25,.85)*h,R.uniform(.05,.10)*r) for _ in range(5)]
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
    # Una llama grande y serena, y una vela fina que nunca ardio. Un soplo inclina a la grande; la pequena recibe el fuego; detras, el sol.
    k,c,bg=cielo_oro('industrial_sunset_02_puresky',1.,az=1.0,res='4k',tinte=(.115,.071,.050),comprime=8.,gama=1.25,sat=1.15,alto=(.10,.19,.55),alto_r=(.005,.125))
    AZ=.082; alt=lambda f: mezcla(-.030,.022,suave((f+8)/(n+30)))
    sol(k,c,alt,AZ,radio=.0125,fuerza=5.2,aura=1.9,color=(1.,.40,.085))
    for f in range(1,n+1): bg.inputs[1].default_value=mezcla(.55,1.30,suave((f-20)/(n-25))); bg.inputs[1].keyframe_insert('default_value',frame=f)     # amanece mientras prende
    s.cycles.adaptive_threshold=.02; s.cycles.max_bounces=10
    # repisa de piedra gastada junto al agua
    pi=pbr('rock_ground_02','2k',2.6,1.0,tinte=(.50,.42,.38),rug=.8); V=[];C=[]; nx,ny=190,90; GX,PX=-.038,.0125
    for j in range(ny+1):
        for i in range(nx+1):
            x=(i/nx-.5)*1.5; y=-.42+.72*j/ny; z=.006*noise.noise(Vector((x*5,y*5,1)))+.0030*noise.noise(Vector((x*19,y*19,2)))+.0012*noise.noise(Vector((x*60,y*60,4))); z-=max(0,(y-.13+.05*noise.noise(Vector((x*4,1,3)))+.02*noise.noise(Vector((x*15,1,6)))))**1.4*2.6
            q=min(1,max(0,(math.hypot(x-GX,y)-.030)/.05)); q2=min(1,max(0,(math.hypot(x-PX,y+.004)-.014)/.03)); z*=min(q,q2); V.append((x,y,z))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; C.append((a,a+1,a+nx+2,a+nx+1))
    malla('Repisa',V,C,pi,True)
    agua(6000,loc=(0,0,-3),onda=.30,escala=.55,vel=.5,rug=.10,color=(.010,.009,.010))
    cerro(1500,-1500,1500,60,4.2,520,alto=60,cerca=(.020,.013,.020),lejos=(.060,.028,.020),oro=(.16,.05,.010),az=AZ,abre=.10)
    m1=cera('CeraGrande',(.70,.49,.19),.0)[0]; m2=cera('CeraPequena',(.70,.46,.20),.0)[0]
    pg=vela((GX,0,0),.0255,.066,3,m1); pp=vela((PX,-.004,0),.0095,.0742,8,m2,usada=.30)
    # la llama grande se inclina hacia la pequena, la toca, y se endereza
    HG=.052; HP=.034; G,LG=llama(tuple(pg-Vector((0,0,.0045))),HG,.30,semilla=1,viento=[(1,0),(26,0),(PRENDE-6,.55),(PRENDE+6,.5),(PRENDE+40,0),(n,0)],brillo=1.25)
    cl=[(1,0),(20,.0),(PRENDE-7,1.0),(PRENDE+5,1.03),(PRENDE+42,0),(n,0)]
    for f in range(1,n+1):
        j=0
        while j<len(cl)-2 and f>cl[j+1][0]: j+=1
        p,q=cl[j],cl[j+1]; w=mezcla(p[1],q[1],suave((f-p[0])/max(1,q[0]-p[0]))); G.rotation_euler=(.02*math.sin(f*.13),w*math.radians(63)+w*.05*math.sin(f*.55)+.02*math.sin(f*.09),0); G.keyframe_insert('rotation_euler',frame=f); G.scale=(1,1,1+.42*w); G.keyframe_insert('scale',frame=f)
    Q,LP=llama(tuple(pp-Vector((0,0,.004))),HP,.15,semilla=6,encendida=[(1,0),(PRENDE-1,0),(PRENDE+5,.40),(PRENDE+13,.62),(PRENDE+22,.50),(PRENDE+46,1),(n,1)],viento=[(1,.6),(PRENDE,.7),(PRENDE+30,.0),(n,0)],brillo=1.25)
    luz('AREA',(.7,-.5,.5),.9,(0,0,.06),.4,(.42,.58,1.0)); luz('AREA',(-.55,.75,.40),2.2,(0,0,.05),.35,(1.,.48,.20))
    S=luz('SUN',(0,5,1),0,(0,0,0),.03,(1.,.42,.14)); S.rotation_euler=Vector((-AZ,-1,-.10)).to_track_quat('-Z','Y').to_euler(); anima(S.data,'energy',[(1,.15),(n,1.3)]); S.visible_glossy=False
    halo(.26,.62,1.0)
    cam=camara((0,-.62,.14),(0,0,.14),70,foco=(0,-.004,.085),f=2.6)
    recorrido(cam,[(1,(-.004,-.62,.0985),(-.004,0,.0845)),(n,(.004,-.70,.0965),(-.008,0,.0825))],.0008)
