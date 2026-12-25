"""Resplandor de lente (bloom) por compositor: solo respira alrededor de lo que de verdad brilla."""
import bpy
def halo(fuerza=.35,tam=.55,umbral=1.0,suav=.4,satur=1.0):
    s=bpy.context.scene; g=bpy.data.node_groups.new('Halo','CompositorNodeTree'); g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); s.compositing_node_group=g; s.render.use_compositing=True
    r=g.nodes.new('CompositorNodeRLayers'); r.scene=s; e=g.nodes.new('CompositorNodeGlare'); o=g.nodes.new('NodeGroupOutput'); I=e.inputs; I['Type'].default_value='Bloom'; I['Quality'].default_value='High'
    I['Threshold'].default_value=umbral; I['Smoothness'].default_value=suav; I['Strength'].default_value=fuerza; I['Size'].default_value=tam; I['Saturation'].default_value=satur
    g.links.new(r.outputs['Image'],I['Image']); g.links.new(e.outputs['Image'],o.inputs[0]); return e
