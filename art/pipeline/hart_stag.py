# Plain stag on the Hart's own joints, only used to get a four-legged skeleton (same place and size as hart-150k.glb).
import bpy,sys
from mathutils import Vector as V
out=sys.argv[1];bpy.ops.wm.read_factory_settings(use_empty=True)
C=[]
def line(p,sx=1,both=False):
    for a,b in zip(p,p[1:]):
        A,B=V(a[:3]),V(b[:3]);n=max(2,int((B-A).length/.012))
        for k in range(n+1):
            t=k/n;q=A.lerp(B,t);r=a[3]+(b[3]-a[3])*t
            for s in((1,-1) if both else (1,)):C.append(((q.x*s,q.y,q.z),r,sx))
line([(0,-.17,-.10,.19),(0,.05,-.11,.185),(0,.28,-.09,.17),(0,.50,-.03,.16),(0,.56,-.04,.13)])
line([(0,-.2,.0,.16),(0,-.34,.11,.115),(0,-.44,.25,.085)])
line([(0,-.44,.31,.085),(0,-.56,.30,.065),(0,-.73,.27,.038)])
line([(0,.60,.03,.04),(0,.69,-.08,.035),(0,.70,-.33,.02)])
line([(.05,-.42,.38,.022),(.13,-.38,.43,.012)],both=True)
line([(.10,-.13,-.10,.10),(.10,-.09,-.33,.062),(.10,-.12,-.58,.038),(.10,-.10,-.82,.034),(.10,-.15,-.885,.042),(.10,-.24,-.905,.024)],both=True)
line([(.09,.50,-.06,.13),(.10,.46,-.33,.075),(.10,.64,-.48,.043),(.10,.655,-.82,.034),(.10,.60,-.885,.042),(.10,.51,-.905,.024)],both=True)
import bmesh
bm=bmesh.new()
for c,r,_ in C:
    g=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r)
    for v in g['verts']:v.co+=V(c)
me=bpy.data.meshes.new('stag');bm.to_mesh(me);o=bpy.data.objects.new('stag',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.011;bpy.ops.object.modifier_apply(modifier='r')
m=o.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=6;bpy.ops.object.modifier_apply(modifier='s')
o.data.calc_loop_triangles();m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,20000/len(o.data.loop_triangles));bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.shade_smooth();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project();bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('hide',256,256);im.pixels=[.42,.30,.2,1]*65536;im.pack()
mt=bpy.data.materials.new('hide');mt.use_nodes=True;t=mt.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.9;mt.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);o.data.materials.append(mt)
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB');print('tris',len(o.data.polygons))
