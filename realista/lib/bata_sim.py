"""Simula UNA vez la bata de laboratorio colgada de una percha y la guarda en lib/telas/bata.npz. Origen en el gancho; el frente mira a -Y. Uso: python3 lib/bata_sim.py"""
from telas_sim import *
def bata(largo=.98,h=.0165,cuadros=170):
    nueva(1); H=largo
    # percha de madera: dos brazos que caen y el gancho
    V=[];C=[]; m=40; k=12
    def per(t): x=t*.205; return Vector((x,0,-.075-.052*abs(t)**1.5)),.013+.012*abs(t)**2
    for i in range(m+1):
        c,r=per(2*i/m-1)
        for j in range(k): a=2*math.pi*j/k; V.append((c.x,c.y+r*1.15*math.cos(a),c.z+r*math.sin(a)))
    C=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(m) for j in range(k)]+[tuple(range(k))[::-1],tuple(m*k+j for j in range(k))]
    choca(malla('Percha',V,C,None,True),.004,45)
    esp,me,fd,mf,inf=patron_chaqueta(largo,h); Pe,Te=triangula(esp,h,3); Pf,Tf=triangula(fd,h,9); clave={}; V=[];UV=[];cap=[]; B0=np.array([p for p,q in zip(esp,me) if q])
    def pon(x,y,lado,d): 
        g=.045*min(1,d/.07)**.5; z=y-H-.052-.030+.004; return (x,lado*g,z)
    def agrega(P,T,mm,lado):
        idx=[]
        for i,(x,y) in enumerate(P):
            cos=i<len(mm) and mm[i]; q=(round(x,5),round(y,5))
            if cos and q in clave: idx.append(clave[q]); continue
            j=len(V); V.append(pon(x,y,lado,0 if cos else float(np.hypot(*(B0-np.array((x,y))).T).min()))); UV.append((x,y)); cap.append(0 if lado>0 else 1)
            if cos: clave[q]=j
            idx.append(j)
        return idx,[tuple(idx[i] for i in t) for t in T]
    ie,ce=agrega(Pe,Te,me,1); id_,cd=agrega(Pf,Tf,mf,-1); ii,ci=agrega([(-x,y) for x,y in Pf],Tf,mf,-1)
    ns,cb=inf['ns'],inf['cb']; cuello=ii[ns-1:ns+inf['cf']][::-1]+[ie[k] for k in range(ns+2*cb,ns-1,-1)]+id_[ns-1:ns+inf['cf']]
    o=malla('Bata',V,[t[::-1] for t in ce]+cd+[t[::-1] for t in ci],None,True)
    for v in o.data.vertices: v.co+=noise.noise_vector(v.co*9+Vector((4,4,4)))*.010
    tela(o,.16,20,.9,8,True,0,2,.005,0,8); v=correr(o,cuadros)
    guardar('bata',v,o,UV,dict(capa=np.array(cap,np.int8),cuello=np.array(cuello,np.int32),largo=np.float32(H)))
if __name__=='__main__': bata(cuadros=int(sys.argv[1]) if len(sys.argv)>1 else 170)
