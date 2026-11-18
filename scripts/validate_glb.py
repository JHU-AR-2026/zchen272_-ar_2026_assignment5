import sys,pathlib,bpy,json,math
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from hw5_common import *
args=sys.argv[sys.argv.index('--')+1:];phase=args[0];rel='Q2c/facial_actions.glb' if phase=='q2c' else 'Q2d/final_robot.glb';folder=ROOT/('Q2c' if phase=='q2c' else 'Q2d')
j=glb_json(rel);expected=['Happy','Surprised']+(['Walk'] if phase!='q2c' else [])
assert sorted(a['name'] for a in j['animations'])==sorted(expected)
for a in j['animations']:
    paths=[c['target']['path'] for c in a['channels']]
    assert ('weights' in paths) if a['name']!='Walk' else ('rotation' in paths and 'translation' in paths)
    if a['name']!='Walk':assert set(paths)=={'weights'}
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(ROOT/rel))
objects=list(bpy.context.scene.objects)
print('IMPORTED_OBJECTS',[(o.name,o.type,o.parent.name if o.parent else None) for o in objects])
owners=objects+[o.data.shape_keys for o in objects if o.type=='MESH' and o.data.shape_keys]
bindings={}
for d in owners:
    ad=d.animation_data
    if not ad:continue
    if ad.action:bindings.setdefault(ad.action.name.split('_')[0],[]).append((d,ad.action,ad.action_slot))
    for t in ad.nla_tracks:
        for st in t.strips:
            key=next((n for n in expected if t.name==n or st.action.name==n or st.action.name.startswith(n+'_')),None)
            if key:bindings.setdefault(key,[]).append((d,st.action,st.action_slot))
def select(name):
    for d in owners:
        if d.animation_data:
            d.animation_data.action=None
            for t in d.animation_data.nla_tracks:t.mute=True
        if d.id_type=='KEY':
            for k in d.key_blocks:k.value=0
        if getattr(d,'type',None)=='ARMATURE':
            for p in d.pose.bones:p.matrix_basis.identity()
    for d,a,s in bindings[name]:d.animation_data.action=a;d.animation_data.action_slot=s
    bpy.context.view_layer.update()
def geometry(o):
    dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);mesh=ev.to_mesh();p=[ev.matrix_world@v.co for v in mesh.vertices];ev.to_mesh_clear();return p
def center(o):
    if o.name=='FaceParts' and o.type!='MESH':o=face
    elif o.type!='MESH':o=next(x for x in o.children_recursive if x.type=='MESH')
    p=geometry(o);return Vector([math.fsum(v[c] for v in p)/len(p) for c in range(3)])
face=next(o for o in objects if o.type=='MESH' and o.data.shape_keys)
rep=dict(status='PASS',file=rel,blender=bpy.app.version_string,clips=[dict(name=a['name'],channels=len(a['channels']),paths=sorted(set(c['target']['path'] for c in a['channels']))) for a in j['animations']],bindings={k:[dict(owner=d.name,action=a.name,slot=s.identifier) for d,a,s in v] for k,v in bindings.items()},expressions={},materials=j.get('materials',[]))
assert all(k in bindings for k in expected),str(bindings)
for n in ['Happy','Surprised']:
    select(n);samples=[];pts=[]
    for f in [1,5,10,15,20]:
        bpy.context.scene.frame_set(f);samples.append(dict(frame=f,values={k.name:k.value for k in face.data.shape_keys.key_blocks}));pts.append(geometry(face))
    delta=max((p-q).length for p,q in zip(pts[0],pts[2]));end=max((p-q).length for p,q in zip(pts[0],pts[-1]));assert delta>.025 and end<1e-5,(n,delta,end)
    active=face.data.shape_keys.key_blocks[n];assert abs(samples[2]['values'][n]-1)<1e-5
    assert abs(samples[2]['values']['Surprised' if n=='Happy' else 'Happy'])<1e-5
    rep['expressions'][n]=dict(samples=samples,peak_world_deformation=delta,return_to_neutral_error=end)
if phase!='q2c':
    select('Walk');samples=[]
    for f in [1,7,13,19,25,31,37,43,49]:
        bpy.context.scene.frame_set(f);samples.append(dict(frame=f,centers={name:list(center(bpy.data.objects[name])) for name in ['Body','Head','FaceParts','Arm_L','Arm_R','Thigh_L','Shin_L','Foot_L','Foot_R']}))
    travel=Vector(samples[-1]['centers']['Body'])-Vector(samples[0]['centers']['Body']);assert travel.y<-1
    for name in ['Arm_L','Arm_R','Thigh_L','Shin_L','Foot_L','Foot_R']:
        relative=[Vector(s['centers'][name])-Vector(s['centers']['Body']) for s in samples];assert max((p-relative[0]).length for p in relative)>.035,name
    offset=[Vector(s['centers']['FaceParts'])-Vector(s['centers']['Head']) for s in samples]
    print('WALK_DEBUG',json.dumps(dict(bindings=rep['bindings'],samples=samples,offset_error=max((p-offset[0]).length for p in offset),face_modifiers=[dict(type=m.type,object=m.object.name if m.type=='ARMATURE' and m.object else None) for m in face.modifiers])))
    assert max((p-offset[0]).length for p in offset)<1e-4
    rep['walk']=dict(samples=samples,body_world_translation=list(travel),face_to_head_offset_error=max((p-offset[0]).length for p in offset))
    # Verify original PBR base colors survive the export/import.
    src=json.loads((ROOT/'logs'/'phase1_inspection.json').read_text(encoding='utf8'))
    colors={m['name']:m['nodes'][0]['base'] for o in src['objects'] for m in o.get('materials',[]) if m['nodes']}
    for m in j['materials']:
        if m['name'] in colors:assert max(abs(x-y) for x,y in zip(m['pbrMetallicRoughness']['baseColorFactor'],colors[m['name']]))<1e-5,m['name']
    rep['material_color_check']='PASS - original Principled Base Color factors preserved'
(folder/'validation_metrics.json').write_text(json.dumps(rep,indent=2),encoding='utf8')
text=['PASS: GLB header and binary length verified.',f'PASS: exactly {len(expected)} clips: '+', '.join(expected), 'PASS: imported into clean Blender factory scene; real evaluated mesh vertices measured at frames 1,5,10,15,20.','PASS: independent morph channels; peaks reach 1 and return to neutral with <1e-5 world error.']
if phase!='q2c':text+=['PASS: Walk skeletal rotation and translation sampled at 9 frames.','PASS: arms, thighs, shins and feet move relative to torso; forward translation exceeds 1 unit.','PASS: face stays attached to head; original material base colors verified.','IK is baked to bone transforms; exported playback does not require IK evaluation.']
text+=['Detailed measurements: validation_metrics.json','Screen recording is still a separate assignment requirement. The rendered demo is not a screen capture.']
(folder/'validation_report.txt').write_text('\n'.join(text),encoding='utf8')
save('logs/'+phase+'_reimport_validation.blend')
print('VALIDATION_PASS',json.dumps(rep))

