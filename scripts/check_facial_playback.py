"""Read-only inspection of both saved projects; does not save either source file."""
import bpy, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent

def fcurves(action):
    return [f for slot in action.slots for layer in action.layers for strip in layer.strips
            if strip.type == 'KEYFRAME' for bag in [strip.channelbag(slot)] if bag for f in bag.fcurves]

def sample(keys):
    rows = []
    for frame in [1, 5, 10, 15, 20]:
        bpy.context.scene.frame_set(frame)
        rows.append({'frame': frame, 'Happy': keys.key_blocks['Happy'].value,
                     'Surprised': keys.key_blocks['Surprised'].value})
    return rows

reports = []
for filename in ['HW5_Q2c_completed.blend', 'HW5_completed.blend']:
    bpy.ops.wm.open_mainfile(filepath=str(R / filename))
    face = bpy.data.objects['FaceParts']
    keys = face.data.shape_keys
    ad = keys.animation_data
    report = {'file': filename, 'face': face.name, 'shape_key_datablock': keys.name,
              'active_face_action': ad.action.name if ad.action else None,
              'nla_tracks': [{'name': t.name, 'muted': t.mute,
                              'strips': [{'action': st.action.name, 'start': st.frame_start,
                                          'end': st.frame_end, 'slot': st.action_slot.identifier}
                                         for st in t.strips]} for t in ad.nla_tracks],
              'frame_range': [bpy.context.scene.frame_start, bpy.context.scene.frame_end],
              'shape_geometry': {}, 'actions': {}, 'as_saved_playback': sample(keys)}
    basis = keys.key_blocks['Basis']
    for name in ['Happy', 'Surprised']:
        block = keys.key_blocks[name]
        report['shape_geometry'][name] = {
            'vertices_changed': sum((p.co-q.co).length > 1e-6 for p,q in zip(block.data,basis.data)),
            'max_local_delta': max((p.co-q.co).length for p,q in zip(block.data,basis.data))}
        action = bpy.data.actions[name]
        report['actions'][name] = [{'path': f.data_path,
                                    'keyframes': [list(k.co) for k in f.keyframe_points]}
                                   for f in fcurves(action)]
        for track in ad.nla_tracks: track.mute = True
        ad.action = action
        ad.action_slot = next(s for s in action.slots if s.target_id_type == 'KEY')
        report['actions'][name + '_activated_playback'] = sample(keys)
        assert report['actions'][name + '_activated_playback'][2][name] == 1.0
    rig = bpy.data.objects.get('RobotRig')
    report['active_rig_action'] = rig.animation_data.action.name if rig and rig.animation_data and rig.animation_data.action else None
    reports.append(report)
(R/'logs'/'facial_playback_check.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
print(json.dumps(reports,indent=2))
