"""Las Escrituras. Las letras de Abraham 4 yacen revueltas sobre el libro abierto: nada falta y nada tiene orden todavia.
Con «sino que organizo» se levantan y cada una encuentra su renglon; las once letras de oro perdidas entre ellas forman «organizaron»."""
from bloque_c import *
from nucleo import *
ORDEN=64; ASIENTA=112   # cuadros: se levanta la primera letra, se posa la ultima
AJUSTES=dict(muestras=24,paso=2)
SONIDOS=[(ORDEN,'v2_arena',.11,'largo'),(ORDEN+30,'paper',.08)]
LAR,ALT=.130,.195
def perfil(ang0,cae,largo,n,alza=0,curva=1.6):
    """Hoja que nace en el lomo casi vertical y se tiende: devuelve n+1 puntos (x,z) por longitud de arco."""
    P=[(0,0)]; ds=largo/n
    for i in range(n):
        s=(i+.5)*ds; a=ang0*math.exp(-(s/.0135)**1.15)-cae*min(1,s/.05)+alza*(s/largo)**curva; P.append((P[-1][0]+math.cos(a)*ds,P[-1][1]+math.sin(a)*ds))
    return P
def hoja(lado,pf,z0,alto,m,ny=14,y0=0,onda=0,sem=0,fun=None):
    """Lamina con UV (u: lomo a borde; v: pie a cabeza). lado +1 derecha, -1 izquierda."""
    V=[];C=[];UV=[]; n=len(pf)-1
    for j in range(ny+1):
        for i,(x,z) in enumerate(pf if fun is None else fun(j/ny)):
            q=noise.noise(Vector((x*22,j*.33,sem*3.7)))*onda*(i/n); V.append((lado*(x+.0005),(j/ny-.5)*alto+y0,z0+z+q)); UV.append(((i/n) if lado>0 else 1-i/n,j/ny))
    for j in range(ny):
        for i in range(n): a=j*(n+1)+i; C.append((a,a+1,a+n+2,a+n+1) if lado>0 else (a,a+n+1,a+n+2,a+1))
    o=malla('Hoja',V,C,m,True); u=o.data.uv_layers.new(name='UV'); u.data.foreach_set('uv',[c for l in o.data.loops for c in UV[l.vertex_index]]); return o
def papel(img=None):
    M,a=material('Papel',Roughness=.82); uv=a.obj('UV'); x,y,_=a.xyz(uv); p=a.obj('Object')
    borde=a.m('MINIMUM',a.m('MINIMUM',x,1-x)*.667,a.m('MINIMUM',y,1-y)); b=a.rango(borde+a.ruido(p,55,5)*.05,.02,.115,1,0); man=a.rango(a.ruido(p,38,6,.7),.60,.80)*.5; fib=a.ruido(a.vm('MULTIPLY',p,(900,2600,900)),1,3,.6)
    c=a.mix(b,(.80,.69,.50),(.50,.33,.165)); c=a.mix(man,c,(.55,.36,.18)); c=a.mix(a.rango(fib,.3,.75,0,.13),c,(.52,.40,.25)); n=a.bump(fib*.35+a.ruido(p,300,4)*.8,.00012,.55)
    if img:
        c=a.mix(a.img(img,a.vec(1-x,y))*.055,c,(.2,.13,.08))   # la tinta del reverso se adivina
    a.pon(Base_Color=c,Normal=n); tr=a.nodo('ShaderNodeBsdfTranslucent',{'Color':a.mix(.5,c,(1,.78,.48),'MULTIPLY')}); ms=a.nodo('ShaderNodeMixShader',{0:.22}); a.N.links.new(a.b.outputs[0],ms.inputs[1]); a.N.links.new(tr.outputs[0],ms.inputs[2]); a.sale(ms); return M
def canto():
    """El canto de cientos de hojas: lineas finas irregulares, doradas por el tiempo."""
    M,a=material('Canto',Roughness=.85); p=a.obj('Object'); x,y,z=a.xyz(p); w=a.vec(x*18,y*18,z*5200+a.ruido(p,40,3)*9); l=a.ruido(w,1,2,.7); l2=a.ruido(a.vec(x*7,y*7,z*1500+a.ruido(p,20,2)*6),1,2,.6)
    a.pon(Base_Color=a.mix(a.rango(l,.32,.62),(.20,.115,.05),a.mix(a.ruido(p,45,4),(.66,.49,.28),(.50,.33,.16))),Normal=a.bump(l+l2*1.4,.0009,.9)); return M
def bloque_hojas(lado,pf,z0,m):
    """Macizo de hojas: laterales con el canto visible, en abanico (cada hoja un poco mas corta que la de abajo)."""
    n=len(pf)-1; V=[];C=[]; y=ALT/2
    for s in(-1,1):
        b=len(V)
        for i,(x,z) in enumerate(pf): V+=[(lado*(x+.0004),s*(y-.0004),z0+z-.0003),(lado*(x*1.0+.004*i/n),s*(y-.0004),.0035)]
        for i in range(n): a=b+2*i; C.append((a,a+2,a+3,a+1) if s*lado<0 else (a,a+1,a+3,a+2))
    b=len(V); x,z=pf[-1]; k=10
    for j in range(k+1):
        yy=(j/k*2-1)*(y-.0004); V+=[(lado*(x+.0004),yy,z0+z-.0003),(lado*(x+.0022),yy,(z0+z)*.5),(lado*(x+.004),yy,.0035)]
    for j in range(k):
        for q in(0,1): a=b+3*j+q; C.append((a,a+1,a+4,a+3) if lado<0 else (a,a+3,a+4,a+1))
    return malla('Bloque',V,C,m,False)
def letras(P,sup):
    """1848 letras solidas. sup(pagina,x mm,y mm)-> punto y pendiente sobre el papel. Devuelve mover(cuadro)."""
    D=np.load(os.path.join(os.path.dirname(REC),'lib','bloque_c_img','letras.npz')); pts,lar,gli,L=D['puntos'],D['largos'],D['glifo'],D['letras']; ini=np.r_[0,np.cumsum(lar)]
    def mt(nom,col,rug,metal):
        M,a=material(nom,Metallic=metal); p=a.obj('Object'); u=a.atrib('azar','INSTANCER'); r=a.ruido(p,3.1,4,.6); a.pon(Base_Color=a.mix(r*.6+u*.25,col,tuple(c*1.9+.004 for c in col) if not metal else (.80,.42,.12)),Roughness=a.rango(r,.3,.7,rug,rug+.22),Normal=a.bump(a.ruido(p,9,4,.6),.02,.5)); return M
    MT=(mt('TintaLetra',(.014,.010,.008),.34,0),mt('OroLetra',(1.0,.60,.20),.18,1),mt('Rubrica',(.23,.014,.008),.38,0)); bases=[]; ind={}; cen={}
    for g,mk in sorted({(int(l[1]),int(l[6])) for l in L}):
        cv=bpy.data.curves.new('Letra','CURVE'); cv.dimensions='2D'; cv.fill_mode='BOTH'; cv.extrude=.030 if mk<2 else .011; cv.bevel_depth=.007 if mk<2 else .003; cv.bevel_resolution=1; cv.offset=-.004; ks=np.nonzero(gli==g)[0]; Q=np.concatenate([pts[ini[k]:ini[k+1]] for k in ks]); c=(Q.min(0)+Q.max(0))/2; cen[g]=c
        for k in ks:
            q=pts[ini[k]:ini[k+1]]-c; sp=cv.splines.new('POLY'); sp.points.add(len(q)-1); sp.points.foreach_set('co',np.c_[q,np.zeros(len(q)),np.ones(len(q))].astype(np.float32).ravel()); sp.use_cyclic_u=True
        o=bpy.data.objects.new('L',cv); bpy.context.scene.collection.objects.link(o); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        o=bpy.data.objects.new('L',me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); me.materials.append(MT[mk]); ind[g,mk]=len(bases); bases.append(o)
    N=len(L); g=np.random.default_rng(23); tipo=np.array([ind[int(l[1]),int(l[6])] for l in L]); cu=L[:,4]*.001; pag=L[:,0].astype(int); mk=L[:,6].astype(int)
    X=L[:,2]+np.array([cen[int(k)][0] for k in L[:,1]])*L[:,4]; Y=L[:,3]-np.array([cen[int(k)][1] for k in L[:,1]])*L[:,4]
    Fi=np.empty((N,3)); Rf=np.zeros((N,3)); Ca=np.empty((N,3)); Rc=np.empty((N,3)); alto=cu*.037
    for i in range(N):   # orden: en su renglon, acostada sobre la curva del papel
        p,an=sup(pag[i],X[i],Y[i]); Fi[i]=p; Rf[i,1]=-an; Fi[i]+=np.array((-math.sin(an),0,math.cos(an)))*alto[i]
    aire=g.random(N)<.20; aire[mk==2]=False; vis=[(1,34,70),(1,62,52),(1,95,84),(1,48,102),(1,108,40),(1,24,118),(1,82,118),(0,96,74),(1,70,86),(1,112,108),(0,70,110)]; k_oro=0
    for i in range(N):   # caos: montones desiguales sobre las dos paginas, y algunas en el aire
        while True:
            pg=int(g.random()<.56); x=g.uniform(3,127); y=g.uniform(4,191); d=.5+.9*noise.noise(Vector((x*.045+pg*7,y*.045,3)))+.4*noise.noise(Vector((x*.13,y*.13,pg*5)))
            if g.random()<d: break
        if mk[i]==1: pg,x,y=vis[k_oro%11]; k_oro+=1; aire[i]=False
        if mk[i]==2: pg,x,y=1,58,98
        p,an=sup(pg,x,y); giro=g.uniform(-math.pi,math.pi) if mk[i]!=2 else -.62; tx,ty=g.normal(0,.16,2)
        nor=Vector((-math.sin(an),0,math.cos(an))); M=Matrix.Rotation(-an,3,'Y')@Matrix.Rotation(giro,3,'Z')@Euler((tx if mk[i]<2 else .05,ty if mk[i]<2 else .04,0)).to_matrix(); h=alto[i]+cu[i]*.42*math.hypot(tx,ty)*(mk[i]<2)+(abs(g.normal(0,.0005)) if mk[i]==0 else .0009)
        if aire[i]: M=Euler(g.uniform(-math.pi,math.pi,3)).to_matrix(); h=.004+.075*g.random()**1.5
        Ca[i]=np.array(p)+np.array(nor)*h; Rc[i]=M.to_euler()
    Rc=Rf+((Rc-Rf+math.pi)%(2*math.pi)-math.pi); W=np.where(aire[:,None],g.normal(0,.35,(N,3)),0); V=np.where(aire[:,None],g.normal(0,.0022,(N,3)),0); ren=L[:,5]/max(1,L[:,5].max())
    dur=24+g.random(N)*7; t0=ORDEN+(ASIENTA-ORDEN-31)*(ren*.8+.2*g.random(N)); t0[mk==1]=ASIENTA-31+np.linspace(-4,0,(mk==1).sum()); dur[mk==1]=27; t0[mk==2]=ORDEN+2; dur[mk==2]=30; sube=.010+.026*g.random(N); sube[mk==2]=.016; lado=g.normal(0,.010,(N,2)); esc=cu.copy()
    o,pon=instancias('Letras',bases,Ca,tipo,esc,Rc); o.parent=P
    def mover(f):
        t=np.minimum(f,t0)/24; e=liso((f-t0)/dur)[:,None]; a=Ca+V*t[:,None]; r=Rc+W*t[:,None]; b=np.sin(math.pi*e[:,0]); q=a+(Fi-a)*e; q[:,2]+=sube*b; q[:,:2]+=lado*b[:,None]; pon(q,r+(Rf-r)*np.clip(e*1.12,0,1))
    return mover
def libro(s):
    """El libro abierto con sus letras. Devuelve (padre, mover(cuadro))."""
    D=os.path.join(os.path.dirname(REC),'lib','bloque_c_img'); iz=bpy.data.images.load(D+'/pagina_izq.png'); de=bpy.data.images.load(D+'/pagina_der.png')
    for i in(iz,de): i.colorspace_settings.name='Non-Color'
    pd,pi,pb,mc=papel(iz),papel(de),papel(),canto(); z0=.0045; n0=64
    # cubierta de cuero y guardas
    cu=pbr('fabric_leather_02','2k',7,1.0,tinte=(.30,.17,.10)); L=[]
    for l in(-1,1): o=caja((LAR+.012,ALT+.012,.0034),(l*((LAR+.012)/2+.003),0,.0017),cu,.0012); L.append(o)
    L.append(caja((.02,ALT+.012,.003),(0,0,.0012),cu,.001))
    for lado,m,a0,cae in((1,pd,1.13,.075),(-1,pi,1.05,.095)):
        pf=perfil(a0,cae,LAR-.002,n0); L.append(bloque_hojas(lado,pf,z0,mc)); L.append(hoja(lado,perfil(a0,cae,LAR-.002,n0),z0,ALT,pb))
        for k in range(5):   # hojas sueltas: cada una con su propia curva
            r=random.Random(k*7+lado); L.append(hoja(lado,perfil(a0+.02*k,cae-.010*(k+1)*r.uniform(.6,1.4),LAR-.0025*r.random(),n0),z0+.00016*(k+1),ALT-.001*r.random(),pb,onda=.0012,sem=k+lado*9,y0=r.uniform(-.0006,.0006)))
        if lado<0: L.append(hoja(lado,perfil(a0+.12,cae-.055,LAR,n0),z0+.0011,ALT,m,ny=20,onda=.0015,sem=31))
    PF=(perfil(1.17,.040,LAR,n0),perfil(1.25,.012,LAR,n0)); L.append(hoja(1,PF[1],z0+.0011,ALT,pd,ny=40))
    def sup(pag,x,y):   # punto del papel a x mm del borde izquierdo impreso e y mm del borde de arriba
        u=x/130 if pag else 1-x/130; q=min(max(u,0),.9999)*n0; i=int(q); (x0,za),(x1,zb)=PF[pag][i],PF[pag][i+1]; k=q-i; X=x0+(x1-x0)*k; Z=za+(zb-za)*k+z0+.0011; m=1 if pag else -1; v=1-y/195
        if not pag: Z+=noise.noise(Vector((X*22,v*20*.33,31*3.7)))*.0015*u
        return (m*(X+.0005),(v-.5)*ALT,Z),math.atan2(zb-za,x1-x0)*m
    # cinta de seda
    ms,a=material('Seda',Base_Color=(.20,.012,.010),Roughness=.38,Sheen_Weight=.5); p=a.obj('UV'); a.pon(Normal=a.bump(a.m('SINE',a.xyz(p)[0]*160),.0002,.5)); V=[];C=[];UV=[]
    pts=[Vector((-.004,.105,.010)),Vector((.001,.06,.0075)),Vector((.0025,-.03,.0075)),Vector((.0,-.099,.0068)),Vector((-.006,-.112,.0045)),Vector((-.016,-.132,.0008)),Vector((-.034,-.150,.0011)),Vector((-.048,-.176,.0009))]
    for i in range(71):
        u=i/70*(len(pts)-1); k=min(int(u),len(pts)-2); q=u-k; P=[pts[max(0,min(len(pts)-1,k+j))] for j in(-1,0,1,2)]; c=.5*((2*P[1])+(P[2]-P[0])*q+(2*P[0]-5*P[1]+4*P[2]-P[3])*q*q+(3*P[1]-P[0]-3*P[2]+P[3])*q**3); d=((P[2]-P[0])).normalized(); w=Vector((0,0,1)).cross(d).normalized()*.0032
        for e in(-1,1): V.append(tuple(c+w*e+Vector((0,0,.0007*e*math.sin(i*.21))))); UV.append(((e+1)/2,i/9))
    for i in range(70): C.append((2*i,2*i+1,2*i+3,2*i+2))
    ci=malla('Cinta',V,C,ms,True); u=ci.data.uv_layers.new(name='UV'); u.data.foreach_set('uv',[c for l in ci.data.loops for c in UV[l.vertex_index]]); ci.modifiers.new('S','SOLIDIFY').thickness=.0003; L.append(ci)
    P=bpy.data.objects.new('Libro',None); s.collection.objects.link(P)
    for o in L: o.parent=P
    P.rotation_euler=(0,0,math.radians(-7))
    return P,letras(P,sup)
def construir(s,n):
    P,mv=libro(s); cada_cuadro(mv)
    # escritorio en penumbra: solo la madera y la ventana dibujada en ella
    plano(2.4,(0,.3,0),pbr('wood_table_worn','2k',1.1,1.0,tinte=(.34,.25,.20),rug=.75))
    # luz de ventana: sol bajo que cruza un cuarteron, rasante sobre el papel
    luz('SPOT',(-1.25,1.05,.74),520,(.05,.02,0),.016,(1.0,.72,.42),angulo=math.radians(17),mezcla=.35); mm=mat('Marco',(.02,.02,.02),.9)
    for q in(-.075,.088): o=caja((.014,.014,1.2),(-.80+.61*q,.70+.79*q,.45),mm,0); o.visible_camera=False
    luz('AREA',(-.9,.5,.9),4,(0,0,0),.6,(.50,.66,1.0)); cielo('lythwood_room',.035,visible=False)
    polvo(900,(0,.10,.16),(.7,.6,.32),.00022,(.006,.004,.004),(1,.9,.75))
    # de las dos paginas revueltas al renglon donde el oro dice «organizaron»
    bpy.context.view_layer.update(); w=lambda x,y,z:P.matrix_world@Vector((x,y,z)); m1=w(.043,-.004,.016); m2=w(.070,.024,.016); c=camara((.10,-.40,.30),tuple(m1),58,foco=tuple(m1),f=9.0)
    recorrido(c,[(1,tuple(m1+Vector((.045,-.285,.245))),tuple(m1)),(n,tuple(m2+Vector((.020,-.170,.185))),tuple(m2))],.0010)
