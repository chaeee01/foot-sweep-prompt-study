#!/bin/bash
# 조건 E — Pod 구간이 끝난 영상을 BLENDER 를 지정해 굽기 · G4 까지 이어 돈다.
set -u
export PIPELINE_VOL=/vol PIPELINE_ENV_ROOT=/workspace BLENDER=/vol/opt/blender-4.5.12-linux-x64/blender
LOGD=/vol/logs/fsps_exp1; SUM=$LOGD/summary_E_resume.tsv
cd /vol/repos/Video2UnityAvatar-Pipeline
until [ -e $LOGD/E_all_done ]; do sleep 20; done
echo "# start $(date -Is) commit $(git rev-parse --short HEAD)" >> $SUM
for v in /vol/data/00_raw/_fsps_exp1/*_E_r*.mp4; do
  id=$(basename $v .mp4); ch=${id%%_*}
  grep -q "^$id	" $SUM && continue
  t0=$(date +%s)
  python3 scripts/orchestrate.py --motion --character ${ch}_fsps --name $id --resume > $LOGD/$id.resume.log 2>&1 < /dev/null
  echo -e "$id\trc=$?\t$(( $(date +%s) - t0 ))s\t$(date -Is)" >> $SUM
done
echo "# done $(date -Is)" >> $SUM
