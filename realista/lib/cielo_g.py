"""Cielo nocturno del bloque G: la Via Lactea de «rogland_clear_night» (Poly Haven, CC0) a 8k, recortada y revelada (sin velo de resplandor) en bloqueg_img/via_lactea.jpg."""
from nucleo import *
from nucleo import _img
from bloqueg import nodos
import bloqueg
U0,U1,E0=0.2799072,0.7999268,-13.14      # tramo del panorama que cubre el recorte: u de U0 a U1, elevacion de E0 a 90 grados
def via_lactea(fuerza=1.0,rot=(0,0,0),luz_=.6,sat=.4,suelo=.05,lomas=1.0,contraste=1.0,tinte=(1,1,1)):
    """La camara y los reflejos ven la Via Lactea; la luz difusa sale del panorama entero, mas gris y tenue. rot: giro del cielo (rad). Devuelve el nodo cuyo inputs[1] es la fuerza."""
    w=bpy.context.scene.world; N,K,mt,mz,ruido=nodos(w); bg=N.nodes['Background']; tc=N.nodes.new('ShaderNodeTexCoord'); mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=rot; K(tc.outputs['Generated'],mp.inputs[0])
    e=N.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(hdri('rogland_clear_night','2k'),check_existing=True); K(mp.outputs[0],e.inputs[0])
    sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(mp.outputs[0],sx.inputs[0]); x,y,z=sx.outputs
    u=mt('SUBTRACT',.5,mt('DIVIDE',mt('ARCTAN2',y,x),2*math.pi)); el=mt('MULTIPLY',mt('ARCTAN2',z,mt('SQRT',mt('ADD',mt('MULTIPLY',x,x),mt('MULTIPLY',y,y)))),180/math.pi)
    cb=N.nodes.new('ShaderNodeCombineXYZ'); K(mt('DIVIDE',mt('SUBTRACT',u,U0),U1-U0),cb.inputs[0]); K(mt('DIVIDE',mt('SUBTRACT',el,E0),90-E0),cb.inputs[1])
    im=N.nodes.new('ShaderNodeTexImage'); im.image=_img(os.path.join(os.path.dirname(os.path.abspath(bloqueg.__file__)),'bloqueg_img','via_lactea.jpg')); im.extension='CLIP'; im.interpolation='Cubic'; K(cb.outputs[0],im.inputs[0])
    ga=N.nodes.new('ShaderNodeGamma'); ga.inputs[1].default_value=contraste; K(im.outputs[0],ga.inputs[0])
    def esc(c,k,t=(1,1,1)): q=N.nodes.new('ShaderNodeVectorMath'); q.operation='MULTIPLY'; K(c,q.inputs[0]); q.inputs[1].default_value=[k*a for a in t]; return q.outputs[0]
    ad=N.nodes.new('ShaderNodeVectorMath'); K(esc(ga.outputs[0],1.6*fuerza,tinte),ad.inputs[0]); K(esc(e.outputs[0],suelo,(.55,.80,1.25)),ad.inputs[1])
    if lomas!=1: q=N.nodes.new('ShaderNodeVectorMath'); q.operation='SCALE'; K(ad.inputs[1].links[0].from_socket,q.inputs[0]); K(mt('ADD',1,mt('MULTIPLY',mt('DIVIDE',mt('SUBTRACT',9,el),7,sat=True),lomas-1)),q.inputs['Scale']); K(q.outputs[0],ad.inputs[1])      # las lomas se leen en la penumbra
    hs=N.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=luz_; K(e.outputs[0],hs.inputs['Color'])
    lp=N.nodes.new('ShaderNodeLightPath'); K(mz(hs.outputs[0],ad.outputs[0],mt('MAXIMUM',lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray'])),bg.inputs[0]); bg.inputs[1].default_value=1; return bg
