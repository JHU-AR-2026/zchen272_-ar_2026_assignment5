import sys,pathlib,bpy,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from hw5_common import *
assert pathlib.Path(bpy.data.filepath).name=='HW5.blend'
source_points={o.name:[list(o.matrix_world@v.co) for v in o.data.vertices] for o in bpy.data.objects if o.type=='MESH'}
face=bpy.data.objects.get('FaceParts')
if not face:
    bpy.ops.object.select_all(action='DESELECT')
    for name in ['Eye_L','Eye_R','Mouth']:bpy.data.objects[name].select_set(True)
    bpy.context.view_layer.objects.active=bpy.data.objects['Mouth'];bpy.ops.object.join();face=bpy.context.object;face.name='FaceParts'
    # Joined vertex coordinates are local to the original Mouth object, with its unapplied scale.
if not face.data.shape_keys:face.shape_key_add(name='Basis')
sk=face.data.shape_keys;basis=sk.key_blocks[0]
adj=[set() for _ in face.data.vertices]
for e in face.data.edges:
    a,b=e.vertices;adj[a].add(b);adj[b].add(a)
todo=set(range(len(adj)));groups=[]
while todo:
    stack=[todo.pop()];ids=set(stack)
    while stack:
        for j in adj[stack.pop()]:
            if j in todo:todo.remove(j);ids.add(j);stack.append(j)
    lo=Vector([min(basis.data[i].co[c] for i in ids) for c in range(3)]);hi=Vector([max(basis.data[i].co[c] for i in ids) for c in range(3)])
    mats=set(p.material_index for p in face.data.polygons if set(p.vertices)&ids)
    mouth=any('mouth' in face.data.materials[m].name.lower() for m in mats)
    groups.append(dict(ids=sorted(ids),center=(lo+hi)/2,kind='mouth' if mouth else 'eye',bounds=[list(lo),list(hi)],materials=[face.data.materials[m].name for m in mats]))
assert len(groups)==3 and sum(g['kind']=='mouth' for g in groups)==1
for name in ['Happy','Surprised']:
    key=sk.key_blocks.get(name) or face.shape_key_add(name=name)
    # The inspected source has no existing deformations, so construct them from the preserved Basis.
    for g in groups:
        sx,sz=((1.4,.72) if g['kind']=='mouth' else (1,.55)) if name=='Happy' else ((.45,1.9) if g['kind']=='mouth' else (1,1.32))
        for i in g['ids']:
            v=basis.data[i].co.copy();v.x=g['center'].x+(v.x-g['center'].x)*sx;v.z=g['center'].z+(v.z-g['center'].z)*sz;key.data[i].co=v
    assert max((v.co-b.co).length for v,b in zip(key.data,basis.data))>.01
sk.animation_data_clear()
for name in ['Happy','Surprised']:
    a=bpy.data.actions.new(name);activate(sk,a) if a.slots else setattr(sk.animation_data_create(),'action',a)
    for frame in (1,10,20):
        for kname in ['Happy','Surprised']:
            k=sk.key_blocks[kname];k.value=float(frame==10 and kname==name);k.keyframe_insert('value',frame=frame,group='Facial expressions')
    assert a.slots[0].target_id_type=='KEY'
    for f in curves(a):
        for k in f.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
    assert len(curves(a))==2
    stash(sk,a)
reset_keys();setup_render()
if not (ROOT/'Q2b'/'Q2b_colored_model.png').exists():render('Q2b/Q2b_colored_model.png')
for name,file in [('Happy','happy.png'),('Surprised','surprised.png')]:
    activate(sk,bpy.data.actions[name]);bpy.context.scene.frame_set(10);render('Q2c/'+file)
reset_keys();bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=20;bpy.context.scene.frame_set(1)
export_glb('Q2c/facial_actions.glb')
j=glb_json('Q2c/facial_actions.glb');assert sorted(a['name'] for a in j['animations'])==['Happy','Surprised']
report=dict(status='EXPORT_STRUCTURE_PASS; clean reimport pending',source='HW5.blend',source_had_faceparts=False,source_had_shape_keys=False,source_had_actions=False,groups=[{**g,'center':list(g['center'])} for g in groups],source_world_vertices=source_points,actions={a.name:[dict(path=f.data_path,keys=[list(k.co) for k in f.keyframe_points]) for f in curves(a)] for a in bpy.data.actions},materials={m.name:list(next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value) for m in face.data.materials})
(ROOT/'logs'/'q2c_creation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
save('HW5_Q2c_completed.blend')
print('Q2C_CREATION_SUCCESS')
