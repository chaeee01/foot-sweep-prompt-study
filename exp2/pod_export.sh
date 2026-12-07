#!/bin/bash
# 실험 2 · 3 준비: 96편의 구운 동작에서 (1) 접지 프레임 JSON, (2) 골격과 동작만 든 FBX 를 낸다.
# G4 판정과 상관없이 모두 내보낸다 (파이프라인은 통과한 클립만 FBX 를 만든다).
# 사용 (Pod): BLENDER=<blender 경로> bash pod_export.sh [캐릭터 ...]   → /vol/data/fsps_exp23/{contacts,fbx}/
set -u
REPO=/vol/repos/Video2UnityAvatar-Pipeline
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT=/vol/data/fsps_exp23
mkdir -p "$OUT/contacts" "$OUT/fbx" "$OUT/logs"
declare -A RIG=([walker]=walker_walk_02_wfix [listener]=listener_apose_06_wfixc [stalker]=stalker_apose_02)
n=0; bad=0
for ch in ${@:-walker listener stalker}; do
  for d in /vol/data/06_rig/${RIG[$ch]}/motions/${ch}_{run,walk}_[ABCD]_r[1-4]; do
    id=$(basename "$d"); b="$d/animated.blend"
    [ -f "$b" ] || { echo "MISSING $id"; bad=$((bad+1)); continue; }
    [ -f "$OUT/contacts/$id.json" ] || "$BLENDER" -b "$b" --python "$HERE/dump_contacts.py" -- --clip "$id" --out "$OUT/contacts/$id.json" > "$OUT/logs/$id.contacts.log" 2>&1
    [ -f "$OUT/fbx/${ch}_fsps@$id.fbx" ] || "$BLENDER" -b --python "$REPO/scripts/export_unity_fbx.py" -- --blend "$b" --out "$OUT/fbx/${ch}_fsps@$id.fbx" --armature-only --take-name "$id" > "$OUT/logs/$id.fbx.log" 2>&1
    if [ -f "$OUT/contacts/$id.json" ] && [ -f "$OUT/fbx/${ch}_fsps@$id.fbx" ]; then n=$((n+1)); else echo "FAILED $id"; bad=$((bad+1)); fi
    echo "$(date +%H:%M:%S) $id done ($n)"
  done
done
echo "# done ok=$n bad=$bad"
