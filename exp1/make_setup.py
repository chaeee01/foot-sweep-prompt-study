#!/usr/bin/env python3
"""실험 1용 캐릭터 폴더(<캐릭터>_fsps)의 character.json · clip_roles.json 을 준비한다. ~/data 는 읽기만 한다.

  python make_setup.py            # 이 폴더의 06_rig/<캐릭터>_fsps/ 에 쓴다
제작 캐릭터와 같은 리그를 가리키되, 역할표와 FBX 출력 폴더(07_unity/<캐릭터>_fsps)를 따로 쓴다.
rig_build 는 넣지 않는다 — 동작 트랙에는 필요 없고, 넣으면 같은 source_sample 을 가리키는 캐릭터가 둘이 되어
외형 트랙의 캐릭터 찾기가 멈춘다.
"""
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.path.expanduser("~/data"))
for ch in ["walker", "listener", "stalker"]:
    src = json.loads((DATA / "06_rig" / ch / "character.json").read_text())
    name = f"{ch}_fsps"
    cfg = {"version": src.get("version", 2), "character": name}
    for k in ("rig_sample", "rig_dir", "blend", "rest_pose", "keyframe"):
        if k in src:
            cfg[k] = src[k]
    cfg["verdict"] = f"실험 1(foot-sweep-prompt-study)용 — 제작 캐릭터 {ch} 의 채택 리그를 그대로 쓴다. 역할표 · FBX 출력만 분리."
    cfg["date"] = "2026-12-04"
    cfg["bake"] = src.get("bake", {})
    clips = {}
    for ac in ["walk", "run"]:
        for c in "ABCDE":   # E = 추가 실험(2026-12-08, 제자리 이동 지시를 뺀 조건)
            for r in (1, 2, 3, 4):
                cid = f"{ch}_{ac}_{c}_r{r}"
                clips[cid] = {"role": "move", "source": cid, "bake": {"ground_align": True}}
    roles = {"version": 1, "character": name,
             "note": "실험 1 역할표(추가 실험 조건 E 24편 포함). 120편 모두 role=move · ground_align=true(11-02 걷기 · 달리기 제작 클립과 같은 값). 수용 기록은 쓰지 않는다.",
             "clips": clips}
    d = HERE / "06_rig" / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "character.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n")
    (d / "clip_roles.json").write_text(json.dumps(roles, ensure_ascii=False, indent=1) + "\n")
    print(name, "rig_dir", cfg["rig_dir"], "bake", cfg["bake"], "clips", len(clips))
