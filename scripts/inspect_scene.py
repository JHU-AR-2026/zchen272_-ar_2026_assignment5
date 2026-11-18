import bpy, json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
report = {'blender': bpy.app.version_string, 'source': bpy.data.filepath, 'objects': []}
for o in bpy.context.scene.objects:
    row = dict(name=o.name, type=o.type, location=list(o.location), rotation=list(o.rotation_euler), scale=list(o.scale), dimensions=list(o.dimensions))
    if o.type == 'MESH':
        row.update(vertices=len(o.data.vertices), polygons=len(o.data.polygons), bounds=[list(o.matrix_world @ __import__('mathutils').Vector(c)) for c in o.bound_box], modifiers=[m.type for m in o.modifiers])
    report['objects'].append(row)
print(json.dumps(report, indent=2))
(root/'logs'/'initial_scene.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('GLTF_EXPORT_OPTIONS', bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
