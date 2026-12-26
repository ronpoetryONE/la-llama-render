from nucleo import *
from bloqueg import *
from carta import *
AJUSTES=dict(muestras=30,paso=2)
SONIDOS=[]          # la lupa no roza el papel: el silencio es el del cuarto
def construir(s,n):
    # La lupa lee letra por letra y se detiene donde deberia estar la firma: solo papel.
    s.cycles.transmission_bounces=10
    ROT=.12; h=carta((0,0,0),rot=ROT,abre=.35,esquina=.003); h.location.z=.00006-min(v.co.z for v in h.data.vertices)   # bien apoyada: sin franja negra en el borde
    def W(x_mm,y_mm,z=0):   # milimetros desde la esquina superior izquierda de la hoja -> mundo
        p=Vector((x_mm/1000-ANCHO/2,ALTO/2-y_mm/1000,z)); return Matrix.Rotation(ROT,3,'Z')@p
    plano(3,(0,0,0),pbr('dark_wood','2k',1.6,1.0,tinte=(.55,.42,.34),rug=.9))
    # lupa: aro de laton, mango de ebano, lente biconvexa de verdad (la ampliacion es refraccion)
    L=vacio(); br=metal('LatonLupa',(.80,.53,.22),rug=.16,edad=.45,escala=90); ra=.031
    aro=torno(redondea([(ra-.0012,-.0030),(ra+.0022,-.0034),(ra+.0030,-.0022),(ra+.0030,.0022),(ra+.0022,.0034),(ra-.0012,.0030),(ra-.0016,.0012),(ra-.0016,-.0012),(ra-.0012,-.0030)],.0006),br,160,padre=L)
    vid=mat('Vidrio',(1,1,1),.0,trans=1,ior=1.52); le=lente(ra,.100,.100,.0016,vid,48,160); le.parent=L; le.visible_shadow=False
    ej=vacio((ra+.0028,0,0),(0,math.radians(90),0),L)
    torno(redondea([(0,0),(.0042,0),(.0042,.004),(.0030,.0055),(.0030,.013),(.0050,.0145),(.0050,.018),(.0044,.0195),(.0044,.030),(.0056,.031),(.0056,.034),(0,.034)],.0004),br,64,padre=ej)
    eb=mat('Ebano',(.016,.008,.005),.28,capa=.35)
    torno(redondea([(0,.0335),(.0052,.0335),(.0060,.040),(.0070,.055),(.0074,.075),(.0070,.095),(.0062,.108),(.0066,.112),(.0058,.118),(.003,.121),(0,.1215)],.0015),eb,64,padre=ej)
    # recorrido de la lupa: relee la ultima linea y cruza hacia el vacio de la firma
    alt=.031; T=[W(50,160),W(86,164),W(103,189)]
    def lup(f):
        q=(f-1)/(n-1); q=.35*q+.65*suave(q); return T[0]*(1-q)**2+T[1]*2*q*(1-q)+T[2]*q*q,q
    for f in range(1,n+1):
        p,q=lup(f); L.location=(p.x,p.y,alt+.0008*math.sin(f*.05)); L.rotation_euler=tuple((Matrix.Rotation(math.radians(17+.8*math.sin(f*.043)),3,'X')@Matrix.Rotation(math.radians(5+.6*math.sin(f*.031+1)),3,'Y')@Matrix.Rotation(math.radians(-31+5*q),3,'Z')).to_euler()); L.keyframe_insert('location',frame=f); L.keyframe_insert('rotation_euler',frame=f)
    # el sobre de donde salio, vacio, medio en la sombra, y su lacre roto
    pa=mat('Sobre',(.50,.40,.27),.85); so=vacio(tuple(W(238,118,.0012)),(0,0,.12-.42)); caja((.165,.115,.0014),(0,0,0),pa,.0005).parent=so
    fl=malla('Solapa',[(-.081,.057,.001),(.081,.057,.001),(.012,.118,.013),(-.012,.118,.013)],[(0,1,2,3)],pa); fl.modifiers.new('S','SOLIDIFY').thickness=.0006; fl.parent=so
    la=torno(redondea([(0,.0030),(.0075,.0028),(.0085,.0040),(.0110,.0036),(.0118,.0008),(.0118,0)],.0008),mat('Lacre',(.20,.012,.010),.30,capa=.3),48,padre=so); la.location=(-.004,.010,.001)
    for v in la.data.vertices: v.co.xy*=1+.10*noise.noise(Vector((v.co.x*170,v.co.y*170,2)))
    # una sola fuente: el haz rasante de una lampara de mesa, atras a la izquierda
    luz('SPOT',(-.27,.12,.125),13,(-.02,-.07,0),.010,(1.0,.74,.46),angulo=math.radians(37),mezcla=1.0)
    luz('AREA',(.6,.9,.7),2.6,(0,0,0),.30,FRIO); luz('AREA',(-.15,.55,.42),1.5,(0,-.05,.02),.22,(1.0,.70,.40))      # la segunda solo enciende el laton del aro
    # la camara enfoca la imagen virtual que forma la lente (16 mm bajo el papel): solo lo que mira la lupa esta nitido
    c=camara((.05,-.30,.20),(0,-.05,0),62,foco=.3,f=5.0); a,_=lup(1); b,_=lup(n); D=c.data.dof
    def pos(p,dx,d,el): return (p.x+dx+.012,p.y-d*math.cos(el),d*math.sin(el))
    recorrido(c,[(1,pos(a,.03,.325,math.radians(64)),(a.x+.030,a.y+.011,0)),(n,pos(b,-.01,.285,math.radians(67)),(b.x-.018,b.y+.008,0))],.0006)
    for f in range(1,n+1): D.focus_distance=.325+(.285-.325)*(f-1)/(n-1)+.017; D.keyframe_insert('focus_distance',frame=f)
