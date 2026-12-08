# -*- coding: utf-8 -*-
# blender -b --python arms.py -- <fbx_dir> <out.json> [limit]
import bpy, sys, glob, json, os

a = sys.argv[sys.argv.index('--') + 1:]
src, out = a[0], a[1]
limit = int(a[2]) if len(a) > 2 else 0
files = sorted(glob.glob(os.path.join(src, '*.fbx')))
if limit:
    files = files[:limit]
res = {}
WANT = ['Pelvis', 'Spine3', 'Neck', 'Head', 'L_Wrist', 'R_Wrist', 'L_Shoulder', 'R_Shoulder', 'L_Elbow', 'R_Elbow']
for f in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    names = [b.name for b in arm.pose.bones]
    if f == files[0]:
        print('BONES', names)
    act = arm.animation_data.action if arm.animation_data else None
    fr = act.frame_range if act else (0, 239)
    sc = bpy.context.scene
    rec = {k: [] for k in WANT if k in names}
    for t in range(int(fr[0]), int(fr[1]) + 1, 2):
        sc.frame_set(t)
        for k in rec:
            p = arm.matrix_world @ arm.pose.bones[k].head
            rec[k].append([round(p.x, 4), round(p.y, 4), round(p.z, 4)])
    clip = os.path.basename(f).split('@')[1][:-4]
    res[clip] = {'range': [fr[0], fr[1]], 'pos': rec}
    print('DONE', clip, len(next(iter(rec.values()))) if rec else 0)
json.dump(res, open(out, 'w'))
