from bodegon import *
# «Cambio cada dia y envejezco»: time-lapse. El sol cruza la mesa dos veces y se va; la fruta se arruga y se oscurece. Una sola toma, camara casi quieta.
AJUSTES=dict(muestras=28,paso=1)
SONIDOS=[]     # el tiempo pasa en silencio
def construir(s,n):
    mesa=pbr('wood_table_worn','2k',1.2,1.3,tinte=(.50,.46,.42),rug=.9); plano(1,(.1,.15,0),mesa,1).scale=(2.6,1.15,1)
    pared=pbr('grey_plaster_03','2k',.6,1.0,tinte=(.52,.56,.60)); w=plano(5,(.62,.72,.75),pared,1); w.rotation_euler=(math.radians(90),0,0)
    bowl=modelo('wooden_bowl_01','2k',(0,.06,0),(0,0,.6),1.08)
    G,A,P='food_pomegranate_01','food_apple_01','food_pears_asian_01'
    F=[(G,(-.074,.075,.026),(.35,.25,.3),1.0,1),(A,(.012,.000,.024),(-.25,.15,1.2),1.0,2),(G,(.080,.070,.028),(-.3,-.35,2.0),.94,3),(A,(-.005,.135,.028),(.3,0,2.6),.98,4),(G,(.010,.062,.096),(.12,-.28,4.0),.92,5)]
    # cada fruta envejece a su manera: unas se hunden, otras apenas se arrugan
    for k,(nm,l,r,e,sm) in enumerate(F): fruta(nm,l,r,e,n,sm*7.1,(.17,.20,.10,.24,.13)[k],(3,1,9,1,6)[k],n,corteza=(.0026,.0030,.0016,.0034,.0020)[k],oscuro=((.095,.034,.014),(.10,.045,.016),(.075,.016,.012),(.07,.03,.012),(.085,.022,.012))[k],cae=(.06,.09,.02,.12,.04)[k],baja=.016 if k==4 else 0)
    fruta(A,(.222,-.045,0),(.12,.3,.5),.98,n,61,.21,3,n,corteza=.0030,cae=.12); fruta(G,(-.215,-.02,0),(1.15,.0,-.5),1.0,n,77,.13,5,n,corteza=.0020)
    # ventana a la izquierda: cuarterones que barren la mesa y la pared
    hu=mat('Muro',(.3,.3,.3),.9); X=-1.35; H=[]
    for tam,loc in(((.04,4,1.2),(X,0,-.38)),((.04,4,2),(X,0,2.42)),((.04,2,1.4),(X,1.62,.85)),((.04,2,1.4),(X,-1.62,.85))): H.append(caja(tam,loc,hu,0))
    for y in(-.21,.21): H.append(caja((.05,.030,1.3),(X,y,.85),hu,.004))
    for z in(.50,.80,1.12): H.append(caja((.05,1.3,.026),(X,0,z),hu,.004))
    for o in H: o.visible_camera=False
    S=luz('SUN',(0,0,3),3,(0,0,0),math.radians(.9),(1,.86,.68)); bg=cielo(None,.05,color=(.40,.60,1.0)); L=luz('AREA',(X+.06,0,.86),6,(0,.05,.05),1.2,(.55,.72,1.0),tam_y=1.2)
    for f in range(1,n+1):
        u=.37+1.27*(f-1)/(n-1); h=u%1; e=math.sin(math.pi*h); az=mezcla(-1.02,.98,h); el=math.radians(10+27*e); d=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),-math.sin(el)))
        S.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); S.keyframe_insert('rotation_euler',frame=f); q=suave(min(1,min(h,1-h)/.13)); S.data.energy=8.0*q; S.data.keyframe_insert('energy',frame=f); S.data.color=mezcla((1,.60,.36),(1,.90,.76),e); S.data.keyframe_insert('color',frame=f)
        w=suave(min(1,h/.36,(1-h)/.13)); bg.inputs[1].default_value=.42-.33*w; bg.inputs[1].keyframe_insert('default_value',frame=f); L.data.energy=46-35*w; L.data.keyframe_insert('energy',frame=f)
    c=camara((.0,-1.05,.30),(0,.04,.085),63,foco=(0,.0,.09),f=4); recorrido(c,[(1,(.05,-1.12,.31),(.0,.04,.088)),(n,(.03,-1.02,.29),(.0,.04,.082))])
