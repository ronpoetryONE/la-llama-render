from cosas import *
AJUSTES=dict(muestras=24)
SONIDOS=[(95.54,'chispa',.5,'A4'),(98.28,'puntada',.45,'D4'),(99.76,'hilo_tension',.45),(100.80,'acorde_puerta',.4)]
def construir(s,n):
    """No queda nadie... y en el polvo quieto se enciende una chispa: el que pregunta sigue ahi. Se posa en la punta del hilo, y el hilo sube."""
    e=Escena(s,n); taller(e,relleno=.45); F=e.f; po=polvo_mesa((-.12,.0),math.radians(14),(1.3,.75),denso=.5)
    O=Vector((.34,.02,.045)); ov,cu=ovillo(.045,.0011,150,(.70,.36,.10),.05,loc=tuple(O)); ov.rotation_euler=(.4,.2,1.0)
    A=Vector((-.143,.098,.0)); B=Vector((.185,-.085,.0016)); lo=[O+Vector((-.02,-.035,-.026)),O+Vector((-.05,-.055,-.0405)),(.26,-.10,.0012),(.235,-.075,.0012),(.21,-.07,.0012),tuple(B)]
    pu=suaviza(lo[::-1]); hilo_vivo(e,pu,.0010,.10,[(98.28,0,98.75,1.05)],.10,10)
    P=subida(e,tuple(O+Vector((.03,.035,-.0435)))); _,pt=hilo_vivo(e,P,.0010,.12,[(98.95,0,100.72,1.0)],.022,26)
    L=luz('POINT',(0,0,0),0,tam=.02,color=(1,.60,.26)); L.visible_camera=False
    for f in range(1,n+1):
        u=min(1,max(0,(f-F(98.95))/(F(100.72)-F(98.95)))); L.location=pt(u)+Vector((-.02,-.03,.03)); L.data.energy=.5*math.sin(math.pi*min(1,u*1.0))**.4 if 0<u<1 else 0; L.keyframe_insert('location',frame=f); L.data.keyframe_insert('energy',frame=f)
    e._lin(L)
    K=[(95.3,tuple(A+Vector((0,0,.006)))),(95.54,tuple(A+Vector((0,0,.006)))),(96.2,tuple(A+Vector((.004,-.004,.022)))),(96.92,tuple(A+Vector((.0,-.004,.026)))),(97.10,tuple(A+Vector((-.012,.0,.022)))),(97.55,tuple(A+Vector((.10,-.09,.075)))),(98.02,tuple(B+Vector((-.02,-.006,.045)))),(98.28,tuple(B+Vector((0,0,.003))),'i')]
    def ca(f):
        p=Vector(e.curva(K,f)) if f<=F(98.28) else B+Vector((0,0,.003)); w=.0022*max(0,min(1,(F(98.0)-f)/12)); return tuple(p+Vector((w*math.sin(f*.31),w*math.cos(f*.23),w*math.sin(f*.41)*.6)))
    def fz(f):
        t=(f-F(95.54)); 
        if t<0: return 0.
        y=min(1,(t+1)/3)*(1+1.4*math.exp(-t/5)); q=(f-F(98.28)); return y*(1+1.2*math.exp(-q/5)) if q>=0 else y
    alma(e,ca,1.15,energia=.10,fuerza=fz,cola=1.0,brillo=22)
    e.quieto=polvo(300,(A.x,A.y,.05),(.5,.4,.12),.00022,(.004,.002,.004))
    e.valor(e.luz_puerta.data,'energy',[(95.3,60),(100.70,60),(100.82,92,'e'),(102.3,66)])
    e.camara([(95.3,dict(ve=(),l=tuple(A+Vector((.055,-.150,.055))),m=tuple(A+Vector((.008,.0,.008))),l2=tuple(A+Vector((.045,-.122,.046))),m2=tuple(A+Vector((.004,.0,.020))),lente=40,f=4.0,foco=tuple(A+Vector((0,0,.006))),foco2=tuple(A+Vector((0,0,.024))))),
     (97.10,dict(ve=(),l=(.02,-.44,.10),m=(.06,.0,.05),l2=(.12,-.34,.075),m2=(.21,-.03,.030),lente=36,f=3.4,foco=(-.05,.0,.05),foco2=(.19,-.08,.01))),
     (98.88,dict(ve=(),l=(.20,-.42,.16),m=(.36,.45,.02),l2=(.16,2.05,.86),m2=(.46,4.1,1.10),lente=26,f=4.5,foco=(.36,.2,.0),foco2=(.45,4.0,1.03),curva='es')),
     (100.72,dict(ve=(),l=(.14,2.62,.92),m=(.45,4.12,1.16),l2=(.18,2.78,.97),m2=(.45,4.12,1.18),lente=30,f=3.6,foco=(.45,4.05,1.04)))])
