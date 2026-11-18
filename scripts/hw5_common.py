import bpy, pathlib, json, struct, math
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parent.parent
def curves(a):
    return [f for s in a.slots for l in a.layers for st in l.strips if st.type=='KEYFRAME' for bag in [st.channelbag(s)] if bag for f in bag.fcurves]
def activate(d,a):
    ad=d.animation_data_create()
    for t in ad.nla_tracks:t.mute=True
    ad.action=a
    ad.action_slot=next(s for s in a.slots if s.target_id_type==d.id_type)
def stash(d,a):
    ad=d.animation_data_create();t=ad.nla_tracks.new();t.name=a.name
    st=t.strips.new(a.name,int(a.frame_range[0]),a);st.action_slot=a.slots[0];st.extrapolation='NOTHING';t.mute=True
    a.use_fake_user=True
def reset_keys():
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and o.data.shape_keys:
            sk=o.data.shape_keys
            if sk.animation_data:
                sk.animation_data.action=None
                for t in sk.animation_data.nla_tracks:t.mute=True
            for k in sk.key_blocks:k.value=0
def setup_render():
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24
    s.render.resolution_x=960;s.render.resolution_y=960;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.film_transparent=False
    s.view_settings.view_transform='AgX';s.render.fps=24
    s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.20,.28,1)
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
    cam=s.camera or bpy.data.objects.get('Camera')
    if not cam:
        data=bpy.data.cameras.new('EvidenceCamera');cam=bpy.data.objects.new('EvidenceCamera',data);s.collection.objects.link(cam)
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=3.95
    aim_camera((0,-7,3.0),(0,0,1.60))
    old=bpy.data.objects.get('Light')
    if old:old.hide_render=True
    for name,loc,power,size in [('Studio_Key',(-3,-4,6),650,5),('Studio_Fill',(3,-2,4),450,4),('Studio_Rim',(0,3,5),700,3)]:
        ob=bpy.data.objects.get(name)
        if not ob:
            data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;ob=bpy.data.objects.new(name,data);s.collection.objects.link(ob)
        ob.location=loc;ob.rotation_euler=(Vector((0,0,1.6))-ob.location).to_track_quat('-Z','Y').to_euler()
def aim_camera(loc,target):
    c=bpy.context.scene.camera;c.location=loc;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler()
def render(path):
    bpy.context.scene.render.filepath=str(ROOT/path);bpy.ops.render.render(write_still=True)
def export_glb(path,rig=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type in ('MESH','ARMATURE') and not o.name.startswith('Evidence'):o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/path),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_merge_animation='ACTION',export_force_sampling=True,export_frame_range=False,export_frame_step=1,export_morph=True,export_morph_animation=True,export_optimize_animation_size=False,export_def_bones=True,export_rest_position_armature=True,export_current_frame=False,export_cameras=False,export_lights=False,export_extras=True)
def glb_json(path):
    data=(ROOT/path).read_bytes();magic,version,size=struct.unpack_from('<III',data);assert magic==0x46546c67 and version==2 and size==len(data)
    n,t=struct.unpack_from('<II',data,12);assert t==0x4e4f534a
    return json.loads(data[20:20+n])
def save(path):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/path))
