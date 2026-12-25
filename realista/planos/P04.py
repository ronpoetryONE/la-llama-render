from nucleo import *
from efectos_a import *
AJUSTES=dict(muestras=30,paso=3)
def construir(s,n):
    # Una lente de laton cuelga de su cadena y pasa como un pendulo lento ante lo que hay en el mundo: piedra, flor, fruto, caracola. Refraccion real.
    s.cycles.transmission_bounces=8; s.cycles.max_bounces=9; s.cycles.diffuse_bounces=2; s.cycles.adaptive_threshold=.06; s.cycles.blur_glossy=0
    halo(.18,.5,1.2); cielo(None,.05,color=(.35,.55,1.0))
    me=pbr('slate_floor','2k',1.15,1.0,tinte=(.42,.46,.55),rug=1.0); plano(3,(0,.6,0),me)
    fo=plano(6,(0,2.6,1.4),pbr('plastered_stone_wall','1k',.35,1,tinte=(.20,.25,.34))); fo.rotation_euler=(math.pi/2,0,0)
    X=(-.345,-.115,.115,.345)
    p=modelo('moon_rock_03','2k',(X[0],.012,-.001),(0,0,.5),1.62); solo_lod(p)
    f=flor(.052); f.location=(X[1],.010,.040); f.rotation_euler=(math.radians(66),.10,.15)
    cv=bpy.data.curves.new('Tallo','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.0019; cv.bevel_resolution=4; cv.materials.append(mat('Tallo',(.10,.16,.06),.5,sss=.2,sesc=.002)); sp=cv.splines.new('BEZIER'); sp.bezier_points.add(2)
    for q,c in zip(sp.bezier_points,((X[1],.012,.040),(X[1]+.012,.060,.010),(X[1]+.055,.135,.003))): q.co=c; q.handle_left_type=q.handle_right_type='AUTO'
    s.collection.objects.link(bpy.data.objects.new('Tallo',cv))
    modelo('food_pomegranate_01','2k',(X[2]+.012,.075,-.002),(.10,-.12,2.1),.80); g=granada_abierta(.042); g.location=(X[2]-.010,-.012,.041); g.rotation_euler=(math.radians(68),.0,-.20)
    granos_sueltos([(X[2]-.062,-.045,0),(X[2]-.052,-.058,0),(X[2]+.040,-.056,0),(X[2]+.052,-.046,0),(X[2]+.028,-.066,0),(X[2]-.078,-.020,0)])
    modelo('lambis_shell','2k',(X[3],.012,.021),(math.radians(48),math.radians(-8),.30),1.45)
    # luz de una ventana alta a la izquierda y detras: rasante, fria
    luz('AREA',(-1.25,.95,.85),150,(-.02,0,.03),.55,(.62,.78,1.0),tam_y=.9); luz('AREA',(1.3,.9,.5),22,(.1,0,.05),.4,(.40,.58,1.0)); luz('AREA',(-.5,-1.2,1.1),9,(0,0,.04),.8,(.6,.75,1.0))
    haz((-1.5,1.35,1.15),(.55,.10,-.10),.10,.42,(.45,.62,1.0),.16,.6)
    luz('SPOT',(-1.4,1.2,2.2),220,(.35,2.6,.35),.2,(.42,.60,1.0),angulo=1.1,mezcla=1)   # la pared recibe un resto de la misma ventana
    # pendulo
    Lp=lupa(curva=.180); 
    for i in range(1,n+1):
        t=(i-1)/(n-1); u=.30*t+.70*suave(t) if False else t; x=mezcla(-.375,.395,u)+.012*math.sin(u*2*math.pi*3+2.4); Lp.location=(x,-.088+.003*math.sin(i*.05),.0635+.010*(x/.4)**2); Lp.rotation_euler=(.03*math.sin(i*.043),-x*.09,.11*math.sin(i*.052+.6)); Lp.keyframe_insert('location',frame=i); Lp.keyframe_insert('rotation_euler',frame=i)
    polvo(260,(0,0,.14),(1.0,.5,.30),.00035,(.012,.0,.004),(.7,.82,1.0))
    c=camara((-.20,-.80,.165),(-.20,0,.058),62,foco=(-.2,.0,.05),f=8.0)
    recorrido(c,[(i,(mezcla(-.265,.275,(i-1)/(n-1)),-.80,.165),(mezcla(-.262,.272,(i-1)/(n-1)),0,.060)) for i in range(1,n+1)],0,foco=False)
