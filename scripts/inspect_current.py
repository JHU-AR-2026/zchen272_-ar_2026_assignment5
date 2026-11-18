import bpy, json, pathlib
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent.parent
def curves(a):
    return [dict(slot=s.name, path=f.data_path,index=f.array_index,keys=[list(k.co) for k in f.keyframe_points]) for s in a.slots for l in a.layers for st in l.strips if st.type=='KEYFRAME' for bag in [st.channelbag(s)] if bag for f in bag.fcurves]
def anim(d):
    a=d.animation_data
    return None if not a else dict(action=a.action.name if a.action else None,slot=a.action_slot.name if a.action_slot else None,drivers=[x.data_path for x in a.drivers],nla=[dict(name=t.name,mute=t.mute,strips=[s.action.name if s.action else None for s in t.strips]) for t in a.nla_tracks])
rep=dict(version=bpy.app.version_string,source=bpy.data.filepath,objects=[],actions=[])
for o in bpy.data.objects:
    d=dict(name=o.name,type=o.type,parent=o.parent.name if o.parent else None,location=list(o.location),scale=list(o.scale),dimensions=list(o.dimensions),animation=anim(o),constraints=[dict(name=c.name,type=c.type) for c in o.constraints])
    if o.type=='MESH':
        d.update(vertices=len(o.data.vertices),bounds=[list(o.matrix_world@Vector(c)) for c in o.bound_box],materials=[dict(name=m.name,diffuse=list(m.diffuse_color),nodes=[dict(name=n.name,type=n.type,base=list(n.inputs['Base Color'].default_value)) for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']) for m in o.data.materials if m],modifiers=[m.type for m in o.modifiers])
        sk=o.data.shape_keys
        if sk:
            d['shape_animation']=anim(sk)
            d['shape_keys']=[dict(name=k.name,value=k.value,max_delta=max((v.co-b.co).length for v,b in zip(k.data,sk.key_blocks[0].data)),changed=sum((v.co-b.co).length>1e-6 for v,b in zip(k.data,sk.key_blocks[0].data))) for k in sk.key_blocks]
        if o.name=='FaceParts':
            adjacency=[set() for v in o.data.vertices]
            for e in o.data.edges:
                a,b=e.vertices;adjacency[a].add(b);adjacency[b].add(a)
            todo=set(range(len(adjacency))); groups=[]
            while todo:
                stack=[todo.pop()];ids=set(stack)
                while stack:
                    for j in adjacency[stack.pop()]:
                        if j in todo:todo.remove(j);ids.add(j);stack.append(j)
                groups.append(dict(count=len(ids),ids=sorted(ids),min=[min(o.data.vertices[i].co[c] for i in ids) for c in range(3)],max=[max(o.data.vertices[i].co[c] for i in ids) for c in range(3)],materials=sorted(set(p.material_index for p in o.data.polygons if set(p.vertices)&ids))))
            d['components']=groups
    rep['objects'].append(d)
for a in bpy.data.actions:rep['actions'].append(dict(name=a.name,slots=[dict(name=s.name,type=s.target_id_type) for s in a.slots],curves=curves(a)))
(R/'logs'/'phase1_inspection.json').write_text(json.dumps(rep,indent=2),encoding='utf8')
print('INSPECTION',json.dumps({**rep,'objects':[{k:v for k,v in x.items() if k!='components'} for x in rep['objects']]}))
props=bpy.ops.export_scene.gltf.get_rna_type().properties
(R/'logs'/'export_api.txt').write_text('\n'.join(f'{p.identifier}: {p.description} '+str([(i.identifier,i.description) for i in p.enum_items] if p.type=='ENUM' else p.default if hasattr(p,'default') else '') for p in props),encoding='utf8')
