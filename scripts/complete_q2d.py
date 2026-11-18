import sys,pathlib,bpy,json,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from hw5_common import *
assert json.loads((ROOT/'Q2c'/'validation_metrics.json').read_text())['status']=='PASS'
assert pathlib.Path(bpy.data.filepath).name=='HW5_Q2c_completed.blend'
scene=bpy.context.scene;reset_keys();scene.frame_start=1;scene.frame_end=49;scene.render.fps=24
meshes=[o for o in scene.objects if o.type=='MESH']
original={o.name:[o.matrix_world@v.co for v in o.data.vertices] for o in meshes}
data=bpy.data.armatures.new('RobotRig');rig=bpy.data.objects.new('RobotRig',data);scene.collection.objects.link(rig);rig.show_in_front=True
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(name,head,tail,parent=None,deform=True):
    b=data.edit_bones.new(name);b.head=head;b.tail=tail;b.use_deform=deform
    if parent:b.parent=data.edit_bones[parent]
    return b
bone('Root',(0,0,0),(0,0,.25))
bone('Torso',(0,0,1.16),(0,0,2.3),'Root')
bone('Head',(0,0,2.3),(0,0,3.1),'Torso')
for side in ['L','R']:
    arm=bpy.data.objects['Arm_'+side];x=arm.location.x;z=max(p[2] for p in [arm.matrix_world@Vector(c) for c in arm.bound_box])
    bone('Arm_'+side,(x,0,z),(x,0,1.18),'Torso')
    x=bpy.data.objects['Thigh_'+side].location.x
    bone('Thigh_'+side,(x,0,1.16),(x,-.025,.60),'Root')
    bone('Shin_'+side,(x,-.025,.60),(x,0,.18),'Thigh_'+side)
    bone('Foot_'+side,(x,0,.18),(x,-.35,.18),'Shin_'+side)
    bone('IK_Foot_'+side,(x,0,.18),(x,-.35,.18),deform=False)
    bone('Pole_Knee_'+side,(x,-1,.6),(x,-1,.85),deform=False)
bpy.ops.object.mode_set(mode='OBJECT')
mapping={o.name:('Torso' if o.name=='Body' else 'Head' if o.name in ['Head','FaceParts'] else o.name) for o in meshes}
for o in meshes:
    group=o.vertex_groups.new(name=mapping[o.name]);group.add(list(range(len(o.data.vertices))),1,'REPLACE')
    mod=o.modifiers.new('Rigid bone attachment','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=False
    world=o.matrix_world.copy();o.parent=rig;o.matrix_world=world
bpy.context.view_layer.update()
# Rest-pose preservation measured before enabling constraints.
preservation={}
for o in meshes:
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();p=[ev.matrix_world@v.co for v in me.vertices];ev.to_mesh_clear()
    preservation[o.name]=max((a-b).length for a,b in zip(original[o.name],p));assert preservation[o.name]<1e-5
iktests={}
for side in ['L','R']:
    pb=rig.pose.bones['Shin_'+side];c=pb.constraints.new('IK');c.name='Leg IK '+side;c.target=rig;c.subtarget='IK_Foot_'+side;c.pole_target=rig;c.pole_subtarget='Pole_Knee_'+side;c.chain_count=2;c.use_stretch=False
    for n in ['Shin_'+side,'Thigh_'+side]:rig.pose.bones[n].ik_stretch=0
    cr=rig.pose.bones['Foot_'+side].constraints.new('COPY_ROTATION');cr.name='Keep sole level';cr.target=rig;cr.subtarget='IK_Foot_'+side;cr.owner_space='WORLD';cr.target_space='WORLD'
    # Determine pole angle from evaluated geometry, rather than assuming bone roll.
    p=rig.pose.bones['IK_Foot_'+side];p.location.z=0 # test by armature-space matrix below
    m=p.bone.matrix_local.copy();m.translation+=Vector((0,-.10,.08));p.matrix=m
    candidates=[]
    for angle in [0,math.pi/2,-math.pi/2,math.pi]:
        c.pole_angle=angle;bpy.context.view_layer.update();knee=rig.pose.bones['Shin_'+side].head.copy();candidates.append((abs(knee.x-p.bone.head_local.x)*10+knee.y,angle))
    c.pole_angle=min(candidates)[1];bpy.context.view_layer.update()
    endpoint=pb.tail.copy();goal=p.head.copy();error=(endpoint-goal).length;assert error<.005,(side,error)
    iktests[side]=dict(pole_angle=c.pole_angle,moved_target=list(goal),ankle=list(endpoint),endpoint_error=error,knee=list(pb.head))
    p.matrix_basis.identity();bpy.context.view_layer.update()
a=bpy.data.actions.new('Walk');rig.animation_data_create().action=a
for p in rig.pose.bones:p.rotation_mode='QUATERNION'
def setworld(name,offset):
    p=rig.pose.bones[name];p.matrix=Matrix.Translation(Vector(offset))@p.bone.matrix_local
def sample_pose(frame):
    t=frame-1;travel=-.025*t
    setworld('Root',(0,travel,-.045+.010*math.cos(4*math.pi*t/24)))
    bpy.context.view_layer.update()
    for side,shift in [('L',0),('R',12)]:
        ph=(t+shift)%24
        if ph<=12:rel=-.15+.30*ph/12;lift=0
        else:
            u=(ph-12)/12;s=u*u*(3-2*u);rel=.15-.30*s;lift=.14*math.sin(math.pi*u)**2
        setworld('IK_Foot_'+side,(0,travel+rel,lift))
        # Knee pole follows the body; the target remains in world space during stance.
        setworld('Pole_Knee_'+side,(0,travel,0))
        arm=rig.pose.bones['Arm_'+side];arm.rotation_mode='XYZ';arm.rotation_euler.x=(1 if side=='L' else -1)*.22*math.cos(2*math.pi*t/24)
    bpy.context.view_layer.update()
    for name in ['Root','IK_Foot_L','IK_Foot_R','Pole_Knee_L','Pole_Knee_R','Arm_L','Arm_R']:
        p=rig.pose.bones[name];p.keyframe_insert('location',frame=frame,group=name);p.keyframe_insert('rotation_euler' if p.rotation_mode=='XYZ' else 'rotation_quaternion',frame=frame,group=name)
for f in range(1,50):scene.frame_set(f);sample_pose(f)
for fc in curves(a):
    for k in fc.keyframe_points:k.interpolation='LINEAR'
stash(rig,a)
# Keep a reusable, separately saved IK authoring state before baking the delivery action.
rig['rigging']='Rigid full-weight components; editable IK source in backups/HW5_IK_authoring.blend'
activate(rig,a);scene.frame_set(1);save('backups/HW5_IK_authoring.blend')
# Capture evaluated IK solution at every frame, then write visual transforms to the same Walk action.
samples={};foot_samples=[]
for f in range(1,50):
    scene.frame_set(f);bpy.context.view_layer.update();samples[f]={p.name:p.matrix.copy() for p in rig.pose.bones}
    foot_samples.append(dict(frame=f,left=list(rig.pose.bones['Foot_L'].head),right=list(rig.pose.bones['Foot_R'].head)))
for p in rig.pose.bones:
    for c in p.constraints:c.mute=True
for fc in list(curves(a)):
    for l in a.layers:
        for st in l.strips:
            bag=st.channelbag(a.slots[0])
            if bag and fc in list(bag.fcurves):bag.fcurves.remove(fc)
for f,matrices in samples.items():
    scene.frame_set(f)
    # Parent-before-child ensures visual matrices convert to the intended local transforms.
    for p in rig.pose.bones:
        p.rotation_mode='QUATERNION';p.matrix=matrices[p.name];bpy.context.view_layer.update()
        p.keyframe_insert('location',frame=f,group=p.name);p.keyframe_insert('rotation_quaternion',frame=f,group=p.name);p.keyframe_insert('scale',frame=f,group=p.name)
for fc in curves(a):
    for k in fc.keyframe_points:k.interpolation='LINEAR'
errors=[]
for f in range(1,50):
    scene.frame_set(f);bpy.context.view_layer.update();errors.append(max(max(abs(x-y) for x,y in zip(p.matrix.col[3],samples[f][p.name].col[3])) for p in rig.pose.bones))
assert max(errors)<1e-4,max(errors)
# Muted constraints retain inspectable IK setup. Exported Walk uses only the baked action.
rig['IK_delivery_note']='IK constraints muted after visual bake. Open backups/HW5_IK_authoring.blend to edit targets.'
setup_render();scene.frame_end=49;scene.frame_set(7);aim_camera((4,-7,3.3),(0,-.6,1.55));scene.camera.data.ortho_scale=4.35
render('Q2d/walking.png')
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
reset_keys();scene.frame_set(1);bpy.context.view_layer.update()
export_glb('Q2d/final_robot.glb',True)
j=glb_json('Q2d/final_robot.glb');assert sorted(x['name'] for x in j['animations'])==['Happy','Surprised','Walk'],[x['name'] for x in j['animations']]
activate(rig,a);scene.frame_set(1)
(ROOT/'logs'/'q2d_rig_metrics.json').write_text(json.dumps(dict(rest_world_vertex_errors=preservation,ik_target_tests=iktests,bake_max_translation_error=max(errors),foot_samples=foot_samples,walk_frames=[1,49],cycles=2,rig_bones=[b.name for b in data.bones]),indent=2),encoding='utf8')
save('HW5_completed.blend');print('Q2D_BUILD_SUCCESS')
