"""Granos (arena, polvo) como nube de puntos nativa de Cycles: decenas de miles de esferas reales a coste minimo.
Bloque E. Todo se calcula en memoria al construir el plano; un manejador coloca los granos en cada cuadro."""
import bpy, numpy as np
from nucleo import *

def nube(nombre,radios,material,posicion):
    """posicion(cuadro) -> matriz (n,3) en metros (o (matriz,radios)). Devuelve el objeto."""
    n=len(radios); pc=bpy.data.pointclouds.new(nombre); pc.resize(n)
    if 'radius' not in pc.attributes: pc.attributes.new('radius','FLOAT','POINT')
    pc.attributes['radius'].data.foreach_set('value',np.asarray(radios,'f')); pc.materials.append(material)
    o=bpy.data.objects.new(nombre,pc); bpy.context.scene.collection.objects.link(o); ult=[None]
    def poner_cuadro(esc,*_):
        f=esc.frame_current
        if ult[0]==f: return
        ult[0]=f; r=posicion(f); a=bpy.data.pointclouds[nombre]
        if isinstance(r,tuple): a.attributes['radius'].data.foreach_set('value',np.asarray(r[1],'f')); r=r[0]
        a.attributes['position'].data.foreach_set('vector',np.asarray(r,'f').ravel()); a.update_tag()
    bpy.app.handlers.frame_change_pre.append(poner_cuadro); poner_cuadro(bpy.context.scene); return o

def mat_arena(nombre='Arena',colores=((.62,.48,.32),(.84,.74,.58),(.90,.84,.72),(.96,.93,.86)),rug=.55,brillo=.35):
    """Cada grano con su tono (azar por punto), algo translucido como cuarzo."""
    M=mat(nombre,colores[0],rug); N=M.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=brillo
    at=N.nodes.new('ShaderNodeAttribute'); at.attribute_name='tono'; cr=N.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements
    e[0].color=(*colores[0],1); e[1].color=(*colores[-1],1)
    for i,c in enumerate(colores[1:-1]): x=e.new((i+1)/(len(colores)-1)); x.color=(*c,1)
    N.links.new(at.outputs['Fac'],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color']); return M
def tono(o,valores):
    a=o.data.attributes.new('tono','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(valores,'f'))
