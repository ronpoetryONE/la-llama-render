from bodegon import *
# «Dependo del aire, del alimento y de quienes me cuidaron»: vanitas nocturna. El foco viaja de la llama (aire) al pan (alimento) y a los retratos vueltos y las cartas (quienes me cuidaron).
AJUSTES=dict(muestras=48,paso=3)
def construir(s,n):
    mesa=pbr('wood_table_worn','2k',1.3,1.3,tinte=(.42,.34,.28),rug=.85); plano(1,(0,.12,0),mesa,1,.95).scale=(2.4,1,1)
    pared=pbr('grey_plaster_03','2k',.7,.8,tinte=(.30,.36,.42)); w=plano(5,(0,1.55,.8),pared,1); w.rotation_euler=(math.radians(90),0,0)
    viento=[(1,0),(84,0),(98,1.0),(108,.35),(118,.85),(134,-.25),(150,0),(n,0)]; enc=[(1,1),(86,1),(100,.50),(109,.85),(119,.55),(136,1.05),(150,1),(n,1)]
    F=lampara((-.27,.02,0),energia=2.6,rot=.5,semilla=3,encendida=enc,viento=viento)
    l=lino((.46,.33),3,170,pbr('rough_linen','2k',5,1.0,tinte=(.80,.72,.62),caja=False)); l.location=(.075,-.015,.0004); l.rotation_euler=(0,0,.22)
    a=pan((.105,.088,.060),.030,2.0); a.location=(.045,.045,.008); a.rotation_euler=(0,0,math.radians(-118))
    b=pan((.088,.080,.056),.000,7.3,2); b.location=(.150,-.050,.010); b.rotation_euler=(math.radians(4),math.radians(-22),math.radians(158))
    migas(a.data.materials[0],(.07,-.075,.0065),70,2,.085)
    mm=mat('MigaM',(.78,.58,.34),.85); [x.data.materials.clear() or x.data.materials.append(mm) for x in bpy.data.objects if x.name.startswith('Miga')]
    v=vaso(); v.location=(-.105,-.085,0)
    # quienes me cuidaron: retratos vueltos hacia la pared y cartas atadas
    m1=modelo('standing_picture_frame_01','2k',(.325,.27,0),(0,0,math.radians(180+24))); m2=modelo('standing_picture_frame_02','2k',(.175,.34,0),(0,0,math.radians(180-14)),.86)
    z=.0005
    for k,(gx,gy,an,cl) in enumerate(((0,0,.05,(.56,.43,.27)),(.004,-.003,-.03,(.66,.56,.40)),(-.005,.002,.09,(.50,.37,.22)),(.002,.004,.0,(.62,.50,.33)),(-.002,-.002,-.06,(.68,.57,.40)))):
        o=sobre(papel(cl,k),sem=k*3); o.location=(.355+gx,.045+gy,z); o.rotation_euler=(0,0,-.42+an); z+=.0038
    c,s_=math.cos(-.44),math.sin(-.44); pt=lambda x,y,h:(.355+x*c-y*s_,.045+x*s_+y*c,h)
    cordel([pt(-.012,-.060,.001),pt(-.012,-.060,z),pt(-.011,-.03,z+.0022),pt(-.012,0,z+.0026),pt(-.012,.03,z+.0020),pt(-.012,.060,z),pt(-.012,.060,.001)]); cordel([pt(-.085,.004,.001),pt(-.085,.004,z),pt(-.05,.003,z+.0026),pt(-.012,.002,z+.0034),pt(.03,.003,z+.0024),pt(.085,.004,z),pt(.085,.004,.001)])
    cordel([pt(-.012,.002,z+.0036),pt(.006,.018,z+.012),pt(.022,.012,z+.008),pt(.010,.001,z+.004),pt(-.012,.002,z+.0045),pt(-.030,-.010,z+.011),pt(-.040,-.024,z+.006),pt(-.024,-.014,z+.0035),pt(-.012,.002,z+.005),pt(.004,-.022,z+.003),pt(.012,-.040,z+.001)],.0008)
    # la luna por una ventana alta, a la derecha y atras: borde azul; relleno minimo
    luz('AREA',(1.25,1.0,1.05),9,(.10,.05,.05),.55,LUNA,tam_y=.8); luz('AREA',(-1.3,-.9,1.0),.9,(.1,.1,.1),.9,FRIO)
    polvo(120,(-.05,.05,.22),(.9,.7,.40),.00045,(.012,.004,.006),(1,.8,.6))
    c=camara((.03,-1.12,.33),(.045,.05,.098),58,foco=1.12,f=2.8); recorrido(c,[(1,(-.02,-1.14,.345),(.030,.05,.098)),(n,(.085,-1.05,.315),(.062,.05,.096))],.0012,foco=False)
    d=lambda p:(Vector(p)-Vector((.03,-1.10,.33))).length
    anima(c.data.dof,'focus_distance',[(1,d((-.27,.02,.1))),(92,d((-.27,.02,.1))),(116,d((.10,-.03,.05))),(136,d((.10,-.03,.05))),(158,d((.29,.22,.06))),(n,d((.29,.22,.06)))])
