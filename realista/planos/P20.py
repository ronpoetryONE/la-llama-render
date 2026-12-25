"""Las Escrituras. Libro antiguo abierto en Abraham 4: el foco cae sobre «organizaron y formaron los cielos y la tierra»."""
from bloque_c import *
from nucleo import *
AJUSTES=dict(muestras=24)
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
def papel(img=None,otra=None):
    M,a=material('Papel',Roughness=.82); uv=a.obj('UV'); x,y,_=a.xyz(uv); p=a.obj('Object')
    borde=a.m('MINIMUM',a.m('MINIMUM',x,1-x)*.667,a.m('MINIMUM',y,1-y)); b=a.rango(borde+a.ruido(p,55,5)*.05,.02,.115,1,0); man=a.rango(a.ruido(p,38,6,.7),.60,.80)*.5; fib=a.ruido(a.vm('MULTIPLY',p,(900,2600,900)),1,3,.6)
    c=a.mix(b,(.80,.69,.50),(.50,.33,.165)); c=a.mix(man,c,(.55,.36,.18)); c=a.mix(a.rango(fib,.3,.75,0,.13),c,(.52,.40,.25)); n=a.bump(fib*.35+a.ruido(p,300,4)*.8,.00012,.55)
    if img:
        t=a.img(img,uv); c=a.mix(t*.93,c,(.030,.020,.014)); n=a.bump(t*-1,.00006,.7,n)
        if otra: c=a.mix(a.img(otra,a.vec(1-x,y))*.055,c,(.2,.13,.08))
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
def construir(s,n):
    D=os.path.join(os.path.dirname(REC),'lib','bloque_c_img'); iz=bpy.data.images.load(D+'/pagina_izq.png'); de=bpy.data.images.load(D+'/pagina_der.png')
    for i in(iz,de): i.colorspace_settings.name='Non-Color'
    pd,pi,pb,mc=papel(de,iz),papel(iz,de),papel(),canto(); z0=.0045; n0=64
    # cubierta de cuero y guardas
    cu=pbr('fabric_leather_02','2k',7,1.0,tinte=(.30,.17,.10)); L=[]
    for l in(-1,1): o=caja((LAR+.012,ALT+.012,.0034),(l*((LAR+.012)/2+.003),0,.0017),cu,.0012); L.append(o)
    L.append(caja((.02,ALT+.012,.003),(0,0,.0012),cu,.001))
    for lado,m,a0,cae in((1,pd,1.13,.075),(-1,pi,1.05,.095)):
        pf=perfil(a0,cae,LAR-.002,n0); L.append(bloque_hojas(lado,pf,z0,mc)); L.append(hoja(lado,perfil(a0,cae,LAR-.002,n0),z0,ALT,pb))
        for k in range(5):   # hojas sueltas: cada una con su propia curva
            r=random.Random(k*7+lado); L.append(hoja(lado,perfil(a0+.02*k,cae-.010*(k+1)*r.uniform(.6,1.4),LAR-.0025*r.random(),n0),z0+.00016*(k+1),ALT-.001*r.random(),pb,onda=.0012,sem=k+lado*9,y0=r.uniform(-.0006,.0006)))
        if lado<0: L.append(hoja(lado,perfil(a0+.12,cae-.055,LAR,n0),z0+.0011,ALT,m,ny=20,onda=.0015,sem=31))
    # la hoja viva: el pie de la pagina respira con una corriente de aire; el texto queda quieto
    def viva(f):
        def g(v):
            t=f/24; q=(.36+.10*math.sin(t*1.25)+.05*math.sin(t*2.9+1))*liso(np.array((.62-v)/.62)); return perfil(1.25,.012,LAR,n0,alza=float(q),curva=5)
        return g
    H=hoja(1,perfil(1.25,.012,LAR,n0),z0+.0011,ALT,pd,ny=40,fun=viva(1)); L.append(H); sem=0
    def mover(f):
        g=viva(f); C=[]
        for j in range(41): C+=[(x+.0005,(j/40-.5)*ALT,z0+.0011+z) for x,z in g(j/40)]
        H.data.vertices.foreach_set('co',np.asarray(C,np.float32).ravel()); H.data.update()
    cada_cuadro(mover)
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
    # escritorio y naturaleza muerta que se hunde en la sombra
    plano(2.4,(0,.3,0),pbr('wood_table_worn','2k',1.1,1.0,tinte=(.34,.25,.20),rug=.75))
    modelo('book_encyclopedia_set_01','1k',(-.10,.62,0),(0,0,.10)); modelo('brass_candleholders','1k',(.02,.275,0),(0,0,.5)); 
    for k,(x,y,z,l,a,h,r,t) in enumerate(((.235,.265,0,.21,.145,.034,.22,(.20,.075,.045)),(.225,.262,.034,.19,.130,.026,.05,(.16,.15,.10)),(.24,.27,.060,.165,.115,.022,.38,(.24,.12,.055)))):   # pila de libros viejos, fuera de foco
        cc=pbr('fabric_leather_02','1k',6+k,1,tinte=t); g=bpy.data.objects.new('Pila',None); s.collection.objects.link(g); g.location=(x,y,z); g.rotation_euler=(0,0,r)
        for o in(caja((l,a,.003),(0,0,.0015),cc,.0012),caja((l,a,.003),(0,0,h-.0015),cc,.0012),caja((l,.006,h),(0,a/2,h/2),cc,.0025),caja((l-.008,a-.006,h-.006),(0,.002,h/2),mc,.0008)): o.parent=g
    caja((3,.05,2),(0,1.15,1),mat('Pared',(.10,.075,.055),.9),0)
    # luz de ventana: sol bajo que cruza un cuarteron, rasante sobre el papel
    so=luz('SPOT',(-1.25,1.05,.74),420,(.04,.02,0),.022,(1.0,.72,.42),angulo=math.radians(34),mezcla=.2); mm=mat('Marco',(.02,.02,.02),.9)
    for q in(-.040,.046): o=caja((.016,.016,1.2),(-.80+.61*q,.70+.79*q,.45),mm,0); o.visible_camera=False
    luz('AREA',(-.9,.5,.9),4,(0,0,0),.6,(.50,.66,1.0)); cielo('lythwood_room',.035,visible=False)
    polvo(900,(0,.10,.16),(.7,.6,.32),.00022,(.006,.004,.004),(1,.9,.75))
    bpy.context.view_layer.update(); foco=P.matrix_world@Vector((.0800,.0290,.0168)); c=camara((.105,-.37,.165),tuple(foco),68,foco=tuple(foco),f=4.0)
    recorrido(c,[(1,(.150,-.375,.142),(foco.x-.018,foco.y+.026,foco.z+.006)),(n,(.095,-.300,.138),(foco.x-.012,foco.y+.013,foco.z+.002))],.0012)
