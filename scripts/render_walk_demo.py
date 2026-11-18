import bpy,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from hw5_common import *
rig=bpy.data.objects['RobotRig'];activate(rig,bpy.data.actions['Walk']);reset_keys();setup_render()
s=bpy.context.scene;s.render.resolution_x=720;s.render.resolution_y=720;s.cycles.samples=12
aim_camera((4,-7,3.3),(0,-.6,1.55));s.camera.data.ortho_scale=4.35
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.012));floor=bpy.context.object;floor.name='EvidenceFloor'
m=bpy.data.materials.new('Evidence floor');m.diffuse_color=(.12,.15,.20,1);m.use_nodes=True;nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.12,.15,.20,1);bs.inputs['Roughness'].default_value=.85;floor.data.materials.append(m)
# Ground strips give a visible fixed world reference for forward motion.
for y in [0,-.6,-1.2,-1.8]:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,y,-.008),scale=(3,.012,.004));bpy.context.object.name='EvidenceMarker'
frames=ROOT/'logs'/'walk_frames';frames.mkdir(exist_ok=True)
s.frame_start=1;s.frame_end=49;s.render.filepath=str(frames/'frame_');s.render.image_settings.file_format='PNG'
bpy.ops.render.render(animation=True)
print('WALK_RENDER_SUCCESS')
