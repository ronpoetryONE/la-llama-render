from nucleo import *
from oficina import *
from nucleo import _img
PRENDE=16                                         # cuadro en que nace la llama
AJUSTES=dict(muestras=28,paso=4)
SONIDOS=[(PRENDE,'v2_fosforo',.12)]
# «Un pequeño Yo Soy»: la Biblia abierta en Éxodo 3, las gafas encima. Nace la llama y aparece, viva y diminuta, en cada cristal.
def pagina(q,lado,a=.158,l=.232,alto=.021,img=None):
    """Mitad del libro abierto: el lomo de hojas sube desde el pliegue y baja al borde. lado=-1 izquierda, 1 derecha."""
    nx,ny=56,30; V=[];C=[];U=[]
    def z(u): return alto*(1-math.exp(-u*11))*(1-.42*u**2.2)+.0035*math.exp(-u*7)*0
    for j in range(ny+1):
        for i in range(nx+1):
            u=i/nx; v=j/ny; V.append((lado*(u*a),(v-.5)*l,z(u)+.0009*noise.noise(Vector((u*3+lado,v*2.5,2)))+.0022*(u**8)*(1-v)**4)); U.append((u if lado>0 else 1-u,v))
    for j in range(ny):
        for i in range(nx): c=(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i); C.append(c if lado>0 else tuple(reversed(c)))
    M=mat('Pagina',(.8,.73,.58),.72); N=M.node_tree; b=N.nodes['Principled BSDF']; im=nodo(N,'ShaderNodeTexImage'); im.image=_img(f'{DAT}/{img}.png',True); im.interpolation='Cubic'; ns=nodo(N,'ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=16; ns.inputs['Detail'].default_value=8; tc=nodo(N,'ShaderNodeTexCoord'); N.links.new(tc.outputs['Object'],ns.inputs['Vector']); cr=nodo(N,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.3; e[0].color=(.60,.49,.33,1); e[1].position=.6; e[1].color=(.80,.73,.58,1); N.links.new(ns.outputs[0],cr.inputs[0]); mx=nodo(N,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=.93; N.links.new(cr.outputs[0],mx.inputs[6]); N.links.new(im.outputs[0],mx.inputs[7]); N.links.new(mx.outputs[2],b.inputs['Base Color'])
    fi=nodo(N,'ShaderNodeTexNoise'); fi.inputs['Scale'].default_value=1400; fi.inputs['Detail'].default_value=3; N.links.new(tc.outputs['Object'],fi.inputs['Vector']); bu=nodo(N,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.22; bu.inputs['Distance'].default_value=.0002; N.links.new(fi.outputs[0],bu.inputs['Height']); N.links.new(bu.outputs[0],b.inputs['Normal'])
    o=malla('Pagina',V,C,M,True); uv=o.data.uv_layers.new(name='UV')
    for k,lp in enumerate(o.data.loops): uv.data[k].uv=U[lp.vertex_index]
    cantos=mat('Cantos',(.66,.55,.36),.8); T=cantos.node_tree; g=nodo(T,'ShaderNodeTexCoord'); mp=nodo(T,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,5,2600); nn=nodo(T,'ShaderNodeTexNoise'); T.links.new(g.outputs['Object'],mp.inputs[0]); T.links.new(mp.outputs[0],nn.inputs['Vector']); r=nodo(T,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.38; r.color_ramp.elements[0].color=(.26,.18,.10,1); r.color_ramp.elements[1].position=.6; r.color_ramp.elements[1].color=(.74,.64,.46,1); T.links.new(nn.outputs[0],r.inputs[0]); T.links.new(r.outputs[0],T.nodes['Principled BSDF'].inputs['Base Color'])
    W=[];D=[]                                                   # cantos de hojas: tres lados
    borde=[j*(nx+1)+nx for j in range(ny+1)]; ab=list(range(nx+1)); ar=[ny*(nx+1)+i for i in range(nx+1)]
    for fila in(borde,ab,ar):
        b0=len(W)
        for k in fila: p=V[k]; W+=[(p[0]*.999,p[1]*.999,p[2]-.0002),(p[0]*1.006,p[1]*1.002,-.0005)]
        for k in range(len(fila)-1): D.append((b0+2*k,b0+2*k+2,b0+2*k+3,b0+2*k+1))
    k=malla('Cantos',W,D,cantos,False); return [o,k]
def construir(s,n):
    q=materiales(); cuarto(q,estante=False); ventana(q,.25,900,6,vel=.5,rmin=.0016,rmax=.0065); londres(.55); escritorio(q); x,y,_=ESC; z=TAPA+.0016
    h=[]; h+=pagina(q,-1,img='exodo_izq'); h+=pagina(q,1,img='exodo_der'); cu=cuero((.028,.010,.007),.5,620,'Tapa',.5)
    for sd in(-1,1): h.append(caja((.166,.243,.004),(sd*.086,0,-.0028),cu,.0014))
    h.append(caja((.02,.243,.003),(0,0,-.0032),cu,.001)); cinta=mat('Cinta',(.16,.012,.012),.5); 
    L=grupo('Biblia',h,(x,y-.12,z+.0048),(0,0,math.radians(9)))
    G=gafas((x+.055,y-.135,z+.0475),(math.radians(-7),0,math.radians(13))); Rl=.34; ls=cristales(G,Rl,4.0); bpy.context.view_layer.update()
    CF=Vector((x+.006,y-.300,z+.086))                                        # camara al final
    # optica exacta: donde poner el farol para que su llama se refleje en el punto elegido del cristal izquierdo
    mw=mallas(G)[0].matrix_world; (c0,r0,_)=ls[0]; mejor=None
    for i in range(41):
        for j in range(41):
            u,w=(i/20-1)*.62,(j/20-1)*.75
            if abs(u-.05)>.28 or w<-.1: continue
            loc=Vector((c0[0]+u*r0,c0[1]+(u*u+w*w)*r0*r0/(2*Rl),c0[2]+w*r0)); pt=mw@loc; ce=mw@Vector((c0[0],c0[1]+Rl,c0[2])); nn=(pt-ce).normalized(); v=(CF-pt).normalized(); rr=(2*nn.dot(v)*nn-v).normalized(); d=(z+LLAMA_Z+.013-pt.z)/rr.z if abs(rr.z)>1e-3 else 9
            if .20<d<.42:
                F=pt+rr*d; fuera=abs(math.atan2(F.x-CF.x,F.y-CF.y)); e=abs(d-.27)*2+abs(w-.30)+abs(u-.10)*.5+(3 if fuera<.6 else 0)+(2 if F.y>y-.335 and abs(F.x-x)<.24 else 0)
                if mejor is None or e<mejor[0]: mejor=(e,F,pt,d,u,w)
    _,F,PT,d,u,w=mejor; print('reflejo: farol',[round(k,3) for k in (F-Vector((x,y,z)))],'dist',round(d,3),'punto',round(u,2),round(w,2)); lam=(F.x,F.y,z-.001)
    K0=[(1,0),(PRENDE,0),(46,.75),(76,1),(n,1)]; lampara(lam,energia=9.5,rot=-1.50,encendida=K0,semilla=2,brillo=4.5)
    a=luz('AREA',(-.3,4.2,2.4),27,(0,1.6,.8),2.0,(.45,.62,1.0)); a.visible_camera=False; a.visible_glossy=True
    c=camara((x+.07,y-.62,z+.19),(x+.05,y-.13,z+.05),70,foco=(x+.05,y-.14,z+.05),f=3.2)
    recorrido(c,[(1,(x-.015,y-.66,z+.205),(x+.035,y-.13,z+.045),62),(n,tuple(CF),tuple(PT+Vector((-.004,0,-.003))),88)],.0,foco=False)
    D=(PT-CF).length; vi=Rl/2*d/(Rl/2+d); print('imagen virtual a',round(vi,3),'detras del cristal, alto',round(.028*Rl/2/(Rl/2+d),4))
    for f in range(1,n+1):      # el foco nace en el aro y, cuando la llama ya arde, pasa a su imagen dentro del cristal
        s.frame_set(f); k=suave((f-84)/62); c.data.dof.focus_distance=(PT-c.matrix_world.translation).length+vi*.9*k; c.data.dof.keyframe_insert('focus_distance',frame=f)
    anima(c.data.dof,'aperture_fstop',[(1,3.2),(84,3.2),(150,6.5),(n,8)])
    # el otro cristal, apenas girado en su aro, para que a mitad del plano las llamas sean dos
    s.frame_set(118); CM=c.matrix_world.translation.copy(); (c1,r1,l1)=ls[1]; u,w=.10,.62; p1=Vector((c1[0]+u*r1,c1[1]+(u*u+w*w)*r1*r1/(2*Rl),c1[2]+w*r1)); n0=Vector((u*r1/Rl,-1,w*r1/Rl)).normalized(); pw=mw@p1
    nm=((CM-pw).normalized()+(F-pw).normalized()).normalized(); nl=(mw.to_3x3().inverted()@nm).normalized(); q_=n0.rotation_difference(nl); print('giro del cristal derecho',round(math.degrees(q_.angle),1)); l1.matrix_basis=Matrix.Translation(p1)@q_.to_matrix().to_4x4()@Matrix.Translation(-p1); s.frame_set(1)
