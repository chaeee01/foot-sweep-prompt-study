#!/bin/bash
# 실험 1 — Pod 에서 한 캐릭터의 영상을 순서대로 동작 트랙에 넣는다.
# 사용: bash run_batch_pod.sh <캐릭터(walker|listener|stalker)> [건너뛸 clip id ...]
# 실패(종료 코드 ≠ 0)해도 다음 영상으로 넘어간다 — 실패한 영상은 다시 생성하지 않고 기록한다(EXPERIMENT_DESIGN 실패 처리).
# 이미 run 폴더가 있는 영상은 건너뛴다(중단 뒤 다시 돌려도 중복 실행하지 않는다).
set -u
CH=$1; shift
SKIP=" $* "
export PIPELINE_VOL=/vol PIPELINE_ENV_ROOT=/workspace
REPO=/vol/repos/Video2UnityAvatar-Pipeline
RAW=/vol/data/00_raw/_fsps_exp1
LOGD=/vol/logs/fsps_exp1
SUM=$LOGD/summary_${CH}.tsv
mkdir -p $LOGD
cd $REPO
echo "# start $(date -Is) commit $(git rev-parse --short HEAD)" >> $SUM
for v in $RAW/${CH}_*.mp4; do
  id=$(basename $v .mp4)
  case "$SKIP" in *" $id "*) continue;; esac
  if ls -d /vol/data/runs/run_${id}_* >/dev/null 2>&1; then
    echo -e "$id\tskip(run exists)\t$(date -Is)" >> $SUM; continue
  fi
  t0=$(date +%s)
  python3 scripts/orchestrate.py --motion --character ${CH}_fsps --video $v --name $id > $LOGD/$id.log 2>&1 < /dev/null
  rc=$?
  echo -e "$id\trc=$rc\t$(( $(date +%s) - t0 ))s\t$(date -Is)" >> $SUM
done
echo "# done $(date -Is)" >> $SUM
