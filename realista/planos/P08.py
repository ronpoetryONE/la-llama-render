from bodegon import *
# «Dependo del aire, del alimento y de quienes me cuidaron»: vanitas nocturna. El foco viaja de la llama (aire) al pan (alimento) y a las cartas atadas y los lentes (quienes me cuidaron).
AJUSTES=dict(muestras=24,paso=3)
SOPLO=84     # la corriente de aire que casi apaga la llama
SONIDOS=[(SOPLO,'whooshSoft',.10,'largo')]
def construir(s,n):
    mesa=pbr('wood_table_worn','2k',1.3,1.3,tinte=(.40,.34,.29),rug=1.25); plano(1,(0,.12,0),mesa,1,.95).scale=(2.4,1,1)
    pared=pbr('grey_plaster_03','2k',.7,.8,tinte=(.30,.36,.42)); w=plano(5,(0,1.55,.8),pared,1); w.rotation_euler=(math.radians(90),0,0)
    viento=[(1,0),(SOPLO,0),(98,1.0),(108,.35),(118,.85),(134,-.25),(150,0),(n,0)]; enc=[(1,1),(SOPLO+2,1),(100,.45),(109,.85),(119,.55),(136,1.05),(150,1),(n,1)]
    F=lampara((-.228,.055,0),energia=8.5,rot=.5,semilla=3,encendida=enc,viento=viento)
    # el asa, recostada hacia atras (la malla del farol trae el asa en alto)
    import bmesh
    fa=max(mallas(F[0]),key=lambda o:o.dimensions.z); fa.data=fa.data.copy(); b=bmesh.new(); b.from_mesh(fa.data); vis=set()
    for v0 in b.verts:
        if v0 in vis: continue
        pila=[v0]; isla=[]; vis.add(v0)
        while pila:
            v=pila.pop(); isla.append(v)
            for e in v.link_edges:
                o_=e.other_vert(v)
                if o_ not in vis: vis.add(o_); pila.append(o_)
        z1=max(v.co.z for v in isla); z0=min(v.co.z for v in isla); an=max(v.co.x for v in isla)-min(v.co.x for v in isla)
        if z1>.27: print('P08 asa',len(isla),round(z0,3),round(z1,3),round(an,3))
        if z1>.27 and an>.06:
            R=Matrix.Rotation(math.radians(-104),3,'X'); piv=Vector((0,sum(v.co.y for v in isla)/len(isla),z0+.004))
            for v in isla: v.co=piv+R@(v.co-piv)
    b.to_mesh(fa.data); b.free()
    l=lino((.46,.33),3,170,pbr('rough_linen','2k',5,1.0,tinte=(.80,.72,.62),caja=False)); l.location=(.075,-.015,.0004); l.rotation_euler=(0,0,.22)
    # pan de verdad: uno entero y otro partido a mano, con la miga hacia la llama
    e=panecillo(1,esc=1.30); e.location=(.070,.085,.008); e.rotation_euler=(0,0,.5)
    a=panecillo(0,.006,2.0,1.30); a.location=(-.004,.000,.007); a.rotation_euler=(0,math.radians(-6),math.radians(-112))
    b=panecillo(0,-.004,7.3,1.30); b.location=(.128,-.052,.030); b.rotation_euler=(math.radians(8),math.radians(-46),math.radians(212))
    migas(mat('MigaT',(.8,.6,.36),.85),(.03,-.075,.0065),70,2,.085)
    mm=mat('MigaM',(.78,.58,.34),.85); [x.data.materials.clear() or x.data.materials.append(mm) for x in bpy.data.objects if x.name.startswith('Miga')]
    v=vaso(); v.location=(-.110,-.070,0)
    # quienes me cuidaron: las cartas guardadas y unos lentes que nadie se quito
    z=.0005
    for k,(gx,gy,an,cl) in enumerate(((0,0,.05,(.56,.43,.27)),(.004,-.003,-.03,(.66,.56,.40)),(-.005,.002,.09,(.50,.37,.22)),(.002,.004,.0,(.62,.50,.33)),(-.002,-.002,-.06,(.68,.57,.40)))):
        o=sobre(papel(cl,k),sem=k*3); o.location=((.335)+gx,.070+gy,z); o.rotation_euler=(0,0,-.42+an); z+=.0038
    c,s_=math.cos(-.44),math.sin(-.44); pt=lambda x,y,h:((.335)+x*c-y*s_,.070+x*s_+y*c,h)
    cordel([pt(-.012,-.060,.001),pt(-.012,-.060,z),pt(-.011,-.03,z+.0022),pt(-.012,0,z+.0026),pt(-.012,.03,z+.0020),pt(-.012,.060,z),pt(-.012,.060,.001)]); cordel([pt(-.085,.004,.001),pt(-.085,.004,z),pt(-.05,.003,z+.0026),pt(-.012,.002,z+.0034),pt(.03,.003,z+.0024),pt(.085,.004,z),pt(.085,.004,.001)])
    cordel([pt(-.012,.002,z+.0036),pt(.006,.018,z+.012),pt(.022,.012,z+.008),pt(.010,.001,z+.004),pt(-.012,.002,z+.0045),pt(-.030,-.010,z+.011),pt(-.040,-.024,z+.006),pt(-.024,-.014,z+.0035),pt(-.012,.002,z+.005),pt(.004,-.022,z+.003),pt(.012,-.040,z+.001)],.0008)
    modelo('round_spectacles','2k',(.262,-.085,.001),(0,0,-.35))
    # la luna por una ventana alta, a la derecha y atras: borde azul; relleno minimo
    luz('AREA',(1.35,.75,.95),17,(.16,.03,.05),.42,LUNA,tam_y=.6); luz('AREA',(-1.3,-.9,1.0),1.6,(.1,.1,.1),.9,FRIO)
    # huella azul de una ventana en la pared del fondo
    g=luz('SPOT',(2.3,-.9,1.45),190,(.42,1.55,.10),.012,LUNA,angulo=math.radians(22),mezcla=.2); hu=mat('Marco',(.02,.02,.02),.9); q=g.matrix_basis; D=(Vector((.42,1.55,.10))-Vector((2.3,-.9,1.45))).normalized(); C0=Vector((2.3,-.9,1.45))+D*.62; ro=g.rotation_euler.copy()
    for tam,off in(((.012,.6,.004),(0,0)),((.6,.010,.004),(0,.036)),((.6,.010,.004),(0,-.036)),((.6,.3,.004),(0,.225)),((.6,.3,.004),(0,-.225)),((.3,.6,.004),(.205,0)),((.3,.6,.004),(-.205,0))):
        o=caja(tam,(0,0,0),hu,0); o.rotation_euler=ro; o.location=C0+ro.to_matrix()@Vector((*off,0)); o.visible_camera=False
    polvo(120,(-.05,.05,.22),(.9,.7,.40),.00045,(.012,.004,.006),(1,.8,.6))
    c=camara((.03,-1.12,.33),(.045,.05,.098),58,foco=1.12,f=2.8); recorrido(c,[(1,(-.02,-1.14,.345),(.030,.05,.098)),(n,(.085,-1.05,.315),(.062,.05,.096))],.0012,foco=False)
    d=lambda p:(Vector(p)-Vector((.03,-1.10,.33))).length
    anima(c.data.dof,'focus_distance',[(1,d((-.215,.055,.1))),(92,d((-.215,.055,.1))),(116,d((.10,-.03,.05))),(136,d((.10,-.03,.05))),(158,d((.30,-.02,.02))),(n,d((.30,-.02,.02)))])
