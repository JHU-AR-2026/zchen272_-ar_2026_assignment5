"""Make a playback-ready copy without changing either completed project."""
import bpy, pathlib, json, hashlib
R = pathlib.Path(__file__).resolve().parent.parent
protected = [R/'HW5_Q2c_completed.blend', R/'HW5_completed.blend']
before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
bpy.ops.wm.open_mainfile(filepath=str(protected[0]))
face = bpy.data.objects['FaceParts']; keys = face.data.shape_keys
ad = keys.animation_data; ad.action = None; ad.use_nla = True
for key in keys.key_blocks: key.value = 0
for track in ad.nla_tracks:
    track.mute = False; track.is_solo = False
    assert len(track.strips) == 1
    strip = track.strips[0]
    strip.frame_start_ui = 1 if strip.action.name == 'Happy' else 31
    print('PREVIEW_STRIP',track.name,strip.frame_start,strip.frame_end,strip.action_frame_start,strip.action_frame_end,strip.scale)
    strip.extrapolation = 'NOTHING'; strip.blend_type = 'REPLACE'; strip.influence = 1
scene = bpy.context.scene
scene.frame_start = 1; scene.frame_end = 60; scene.render.fps = 24
for marker in list(scene.timeline_markers): scene.timeline_markers.remove(marker)
for name, frame in [('Happy start', 1), ('Happy peak', 10), ('Neutral', 21),
                    ('Surprised start', 31), ('Surprised peak', 40), ('Neutral / loop', 51)]:
    scene.timeline_markers.new(name, frame=frame)
bpy.ops.object.select_all(action='DESELECT'); face.select_set(True); bpy.context.view_layer.objects.active=face
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            space=area.spaces.active; space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False; space.shading.type='MATERIAL'
scene.frame_set(1)
output=R/'HW5_Q2c_playback_preview.blend'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output))
# Reopen the saved copy and test exactly what timeline playback evaluates.
bpy.ops.wm.open_mainfile(filepath=str(output))
keys=bpy.data.objects['FaceParts'].data.shape_keys
samples=[]
for frame, happy, surprised in [(1,0,0),(10,1,0),(20,0,0),(30,0,0),(31,0,0),(40,0,1),(50,0,0),(60,0,0)]:
    bpy.context.scene.frame_set(frame)
    values={name:keys.key_blocks[name].value for name in ['Happy','Surprised']}
    assert abs(values['Happy']-happy)<1e-6 and abs(values['Surprised']-surprised)<1e-6,(frame,values)
    samples.append(dict(frame=frame,**values))
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==before[str(p)] for p in protected)
report=dict(status='PASS',preview=str(output),originals_unchanged=True,timeline_samples=samples,
            note='Preview copy only. Original Q2c/Q2d projects, GLB exports and Q3 assets were not modified.')
(R/'logs'/'facial_preview_validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(report,indent=2))
