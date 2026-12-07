#!/usr/bin/env python3
"""실험 2 · 3 준비: 구운 동작(animated.blend)에서 접지 프레임을 그대로 내보낸다.

파이프라인 scripts/gate_g4.py 의 발 쓸기 계산(커밋 90ee10c)과 같은 식을 쓴다.
판정을 새로 하지 않는다. 같이 낸 sweep 값이 G4 판정 파일의 값과 같은지로 확인한다.

사용: blender -b <animated.blend> --python dump_contacts.py -- --clip <id> --out <json>
"""
import argparse
import json
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--clip", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--rig-name", default="SMPL_rig")
a = ap.parse_args(argv)

sc = bpy.context.scene
fps = sc.render.fps / sc.render.fps_base
rig = bpy.data.objects[a.rig_name]
bones = ["Pelvis", "L_Ankle", "R_Ankle", "L_Foot", "R_Foot", "Head"]
frames = list(range(sc.frame_start, sc.frame_end + 1))
P = {x: [] for x in bones}
for f in frames:
    sc.frame_set(f)
    for x in bones:
        P[x].append(list(rig.matrix_world @ rig.pose.bones[x].head))
P = {x: np.array(v) for x, v in P.items()}

# 아래는 gate_g4.py measure() 의 sweep 부분과 같다
H = float(np.median(P["Head"][:, 2] - np.minimum(P["L_Ankle"][:, 2], P["R_Ankle"][:, 2])))
fw = np.concatenate([P["L_Foot"] - P["L_Ankle"], P["R_Foot"] - P["R_Ankle"]])[:, :2].mean(0)
fw = fw / np.linalg.norm(fw)
hv = lambda x: np.gradient(x[:, :2], axis=0) * fps
pel = hv(P["Pelvis"])
skip = int(round(fps))
out = {"clip": a.clip, "fps": fps, "frame_start": sc.frame_start, "frames": len(frames), "skip": skip,
       "H": H, "fw_xy": fw.tolist()}
for s in ("L", "R"):
    foot = P[f"{s}_Foot"]
    z = np.minimum(P[f"{s}_Ankle"][:, 2], foot[:, 2])
    contact = z < np.percentile(z, 5) + 0.03 * H
    contact[:skip] = False
    rel = hv(foot) - pel
    out[f"sweep_{s}"] = round(float(np.median(rel[contact] @ fw)) / H, 3) if contact.any() else None
    out[f"contact_{s}"] = [int(i) for i in np.flatnonzero(contact)]          # 0부터 센 프레임 번호
    out[f"foot_{s}_xyz"] = np.round(foot, 5).tolist()                         # 유니티 값과 대조용 (Blender 좌표, Z 위)
out["pelvis_xyz"] = np.round(P["Pelvis"], 5).tolist()
with open(a.out, "w") as f:
    json.dump(out, f)
print("dump_contacts", a.clip, out["sweep_L"], out["sweep_R"], len(out["contact_L"]), len(out["contact_R"]))
