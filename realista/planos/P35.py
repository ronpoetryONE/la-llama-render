from nucleo import *
from espejo import *
AJUSTES=dict(muestras=32,paso=4)
SONIDOS=[]
def cielo_doble():
    """A un lado (x<0) la noche azul; al otro (x>0) el amanecer. El limite pasa por la llama."""
    w=bpy.context.scene.world; N=w.node_tree; R=Red(N); bg=N.nodes['Background']; tc=R.nodo('ShaderNodeTexCoord'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(tc.outputs['Generated'],sx.inputs[0]); c=[]
    for nom,giro,tin,fz in(('kloofendal_misty_morning_puresky',2.4,(.24,.46,1.0),.24),('qwantani_sunrise_puresky',GIRO_SOL,(1,.66,.36),.30)):
        e=R.nodo('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(hdri(nom,'2k'),check_existing=True); mp=R.nodo('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,giro); R.une(tc.outputs['Generated'],mp.inputs[0]); R.une(mp.outputs[0],e.inputs[0]); m=R.nodo('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m.inputs[0].default_value=1; m.inputs[7].default_value=(*[q*fz for q in tin],1); R.une(e.outputs[0],m.inputs[6]); c.append(m.outputs[2])
    k=R.m('DIVIDE',sx.outputs[0],R.m('SQRT',R.m('ADD',R.m('MULTIPLY',sx.outputs[0],sx.outputs[0]),R.m('ADD',R.m('MULTIPLY',sx.outputs[1],sx.outputs[1]),.0001)))); k=R.m('ADD',k,R.m('MULTIPLY',R.m('SUBTRACT',R.ruido(tc.outputs['Generated'],3,3),.5),.16))
    x=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.rango(k,-.17,.17),x.inputs[0]); R.une(c[0],x.inputs[6]); R.une(c[1],x.inputs[7]); R.une(x.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1
GIRO_SOL=math.radians(-113)
def mat_cerro(g,h):
    """Cerro con aire: la bruma aclara la base."""
    M=mat('Cerro',(.012,.016,.022),.95); N=M.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; ge=R.nodo('ShaderNodeNewGeometry'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(ge.outputs['Position'],sx.inputs[0]); cr=R.nodo('ShaderNodeValToRGB'); R.une(R.rango(sx.outputs[2],-1,h,1,0),cr.inputs[0]); e=cr.color_ramp.elements
    e[0].color=(.10,.045,.022,1) if g else (.006,.014,.036,1); e[1].color=(.80,.36,.15,1) if g else (.040,.095,.23,1); R.une(cr.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.75; return M
def construir(s,n):
    # «Hablan del mismo pequeno yo soy»: la camara rodea la mesa hasta que las dos luces se parten justo en la llama.
    cielo_doble(); s.cycles.sample_clamp_indirect=4
    md=pbr('weathered_brown_planks','2k',1.0,1.2,tinte=(.80,.70,.62)); rnd=random.Random(5)
    for i in range(7):   # tablero de tablas gastadas sobre el agua
        o=caja((.142,1.5,.04),((i-3)*.1445,0,-.02+rnd.uniform(-.0008,.0008)),md,.0045); o.rotation_euler=(rnd.uniform(-.001,.001),rnd.uniform(-.003,.003),rnd.uniform(-.002,.002)); o.data.transform(Matrix.Identity(4))
    caja((1.0,1.46,.03),(0,0,-.058),mat('Travesano',(.02,.015,.012),.8),.004)
    P,F,l=lampara((0,0,0),1.0,2.1,rot=math.radians(20),semilla=5,brillo=3.4)
    agua(500,(0,0,-1.1),onda=.03,escala=.6,vel=.3)
    for i,(az,dist,h,an) in enumerate(((-78,150,15,95),(-48,190,24,120),(-20,230,17,110),(20,240,8,150),(52,200,22,120),(-110,170,20,120))):
        a=math.radians(az); q=Vector((math.sin(a),math.cos(a),0))*dist; tg=Vector((math.cos(a),-math.sin(a),0)); V=[];C=[];m=70; g=az>0
        for k in range(m+1): t=k/m; z=h*math.sin(math.pi*t)**1.3*(1+.4*noise.noise(Vector((t*6,i*9,0)))+.12*noise.noise(Vector((t*30,i*9,2)))); p=q+tg*(t-.5)*an*1.6; V+=[(p.x,p.y,-2),(p.x,p.y,max(-1,z))]
        for k in range(m): C.append((2*k,2*k+2,2*k+3,2*k+1))
        malla('Cerro',V,C,mat_cerro(g,h))
    # rocio sobre la madera
    ag=mat('Rocio',(1,1,1),.0,trans=1,ior=1.33); V=[];C=[]
    for i in range(260):
        x,y=rnd.uniform(-.40,.40),rnd.uniform(-.7,.45)
        if math.hypot(x,y)<.085 or abs((x/.1445+.5)%1-.5)>.44: continue
        r=.0011+.0034*rnd.random()**3; b=len(V); el=rnd.uniform(.8,1.25)
        for j in range(5):
            f=j/4*math.pi/2
            for k in range(14): V.append((x+r*el*math.cos(f)*math.cos(k*math.tau/14),y+r*math.cos(f)*math.sin(k*math.tau/14),r*.55*math.sin(f)+.0004))
        for j in range(4):
            for k in range(14): C.append((b+j*14+k,b+j*14+(k+1)%14,b+j*14+14+(k+1)%14,b+j*14+14+k))
    o=malla('Rocio',V,C,ag,True); o.visible_shadow=False
    c=camara((0,-1.2,.2),(0,0,.135),52,foco=(0,0,.12),f=2.0); prev=None
    for f in range(1,n+1):   # orbita alrededor de la llama; llega a la simetria con «yo soy»
        t=min(1,(f-1)/(n*.93)); e=1-(1-t)**1.7; a=math.radians(mezcla(-60,0,e)); r=mezcla(1.46,1.24,e); l=Vector((-math.sin(a)*r,-math.cos(a)*r,mezcla(.30,.215,e))); m=Vector((0,0,mezcla(.125,.140,e))); q=(m-l).to_track_quat('-Z','Y')
        if prev: q.make_compatible(prev)
        prev=q.copy(); c.location=l; c.rotation_quaternion=q; c.data.dof.focus_distance=(m-l).length; c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f)
