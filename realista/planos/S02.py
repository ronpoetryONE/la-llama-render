from cosas import *
AJUSTES=dict(muestras=22)
SONIDOS=[(14.6,'carretes_cadena',.6),(16.44,'pizz',.5,'D3'),(17.0,'estallido_botones',.8),(17.02,'pizz_acorde',.6,'G3'),(19.16,'carrete',.55),(19.46,'carrete',.6),(19.68,'carrete',.75),(20.05,'boton_gira',.35)]
def construir(s,n):
    """La cadena no se deja parar: se parte en dos y revienta la bandeja de los botones. Los tres ultimos caen con «ni», «sola», «cosa»."""
    e=Escena(s,n); taller(e,relleno=.7); K=.052
    tronco=[(-.86+K*i,-.02+.035*math.sin(i*.42)) for i in range(17)]; t_=lambda i:14.45+i*(16.44-14.45)/16.5; fichas(e,tronco,0,velocidad=t_)
    ux,uy=tronco[-1]; ramas=[]
    for sg in(-1,1): r=[(ux+.050*math.cos(a)*(j+1)*1.0,uy+sg*(.040*(j+1)-.0016*(j+1)**2)) for j,a in enumerate([.55,.45,.38,.32,.26])]; fichas(e,r,0,velocidad=lambda j:16.46+j*.105); ramas.append(r)
    # los tres ultimos: aparte, al otro lado
    ult=[(.62,-.16),(.672,-.150),(.724,-.135)]; fu=fichas(e,ult,0,colores=[(.55,.10,.07),(.75,.52,.18),(.10,.20,.32)],velocidad=lambda i:(19.16,19.46,19.68)[i],giro_final=64)
    bx=(.245,-.02); ba=bandeja((*bx,0),4); e.mueve(ba,rot=[(14.6,(0,0,4)),(16.97,(0,0,4)),(17.10,(0,16,10),'f'),(17.34,(0,0,13),'e'),(17.42,(0,3,13),'f'),(17.52,(0,0,13),'e')],loc=[(14.6,(*bx,0)),(16.97,(*bx,0)),(17.10,(bx[0]+.03,bx[1],.022),'f'),(17.34,(bx[0]+.055,bx[1],0),'e')])
    def ti(f):   # el mundo se frena con los botones en el aire y vuelve con «ni»
        t=(f-e.f(17.0))/24
        if t<0: return 0
        return min(t,.20)*1.0+max(0,min(t,2.12)-.20)*.115+max(0,t-2.12)*1.0
    moldes=[boton(.0062,(.72,.60,.42)),boton(.0055,(.50,.06,.04)),boton(.0070,(.10,.16,.24),2),boton(.0050,(.80,.76,.66)),boton(.0058,(.62,.40,.12),2)]
    m_=bronce(.2,(.80,.52,.20)); moldes.append(torno([(0,.0002),(.0050,.0006),(.0060,.0014),(.0052,.0022),(.0020,.0026),(0,.0026)],m_,26,'BotonOro'))
    rnd=random.Random(6); rep=[(bx[0]+rnd.uniform(-.088,.088),bx[1]+rnd.uniform(-.064,.064),.005+rnd.random()*.018) for _ in range(330)]; rafaga(e,moldes,330,None,17.0,vel=((-.75,.95),(-.95,.62),(1.0,2.75)),tiempo=ti,rep=rep,semilla=5)
    g=e.guante(loc=(-.86,.10,.045),semilla=5)
    g.p(14.62,'susto',gira=170,rueda=0,ant=1)
    g.a(15.05,'relajada',x=-.62,rueda=30,dobla=6,z=.07,gira=184,dur=0); g.p(15.32,'llama',x=-.46,z=.03,dobla=36,rueda=12); g.p(15.72,'relajada',x=-.30,z=.085,rueda=34,dobla=4); g.p(16.02,'llama',x=-.16,z=.03,dobla=38,rueda=10)
    g.p(16.44,'susto',x=-.03,z=.10,rueda=-18,dobla=-6); g.p(16.70,gira=150,rueda=8); g.p(16.92,'pecho',gira=190,dobla=10,x=.02)
    g.p(17.04,'susto',x=.03,y=.16,z=.10,vuelca=20,rueda=-20,gira=180,ant=3); g.a(17.6,'abierta',vuelca=2,rueda=4,z=.13,dobla=-10,x=.10,y=.10); g.a(18.18,dobla=4,rueda=-8,gira=196,indice=10); g.a(18.8,'relajada',rueda=6,dobla=-4)
    g.a(19.12,'llama',x=.70,y=-.02,z=.03,gira=192,dobla=14,rueda=-6,vuelca=0,dur=0); g.p(19.50,'plana',x=.765,z=.012,dobla=22,ant=4); g.p(19.70,'susto',z=.055,x=.79,vuelca=10,dobla=-6); g.a(20.25,'triste',dobla=38,vuelca=0,z=.028)
    g.hornea(); estela(e,g)
    for i,(x,y) in enumerate(ult): polvareda(e,e.f((19.16,19.46,19.68)[i])+4,(x+.03,y,0),n=30,fuerza=.2,semilla=40+i)
    polvareda(e,e.f(17.0),(bx[0],bx[1],.02),n=90,fuerza=.5,semilla=9,dura=70)
    ga=luz('AREA',(.10,.42,.62),0,(.25,-.05,.22),.25,(.62,.76,1)); ga.visible_camera=False; e.valor(ga.data,'energy',[(14.6,0),(16.98,0),(17.15,5.5),(19.0,5.5),(19.1,0,'h')])
    e.camara([(14.6,dict(abre=1.45,con=[lambda f:(-.86+.052*((f-1)/24-(14.45-14.6))/((16.44-14.45)/16.5)+.10,-.02,.0)],l=(-.86,-.62,.12),m=(-.70,.0,.075),l2=(-.04,-.62,.12),m2=(.06,.0,.075),lente=27,f=3.2,curva='l',foco=(-.72,.02,.06),foco2=(.02,.02,.06),golpes=[(16.44,.004)])),
     (16.96,dict(l=(.36,-.60,.075),m=(.235,.02,.20),l2=(.13,-.52,.115),m2=(.225,.02,.215),lente=25,f=3.6,foco=(.12,.10,.2),golpes=[(17.0,.012)])),
     (19.10,dict(abre=1.5,con=[(.62,-.17,0),(.78,-.13,0)],l=(.48,-.58,.10),m=(.70,-.10,.08),l2=(.505,-.54,.10),lente=33,f=3.2,foco=(.69,-.14,.04),golpes=[(19.24,.002),(19.54,.002),(19.80,.004)]))])
