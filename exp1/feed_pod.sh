#!/bin/bash
# 실험 1 — 맥북에서 영상 생성이 캐릭터 단위로 끝나는 대로 Pod 에 올리고 배치를 건다.
# 사용: bash feed_pod.sh <IP> <포트> <생성 로그>
# listener 32편이 끝나면(= stalker 첫 편 생성 시작 또는 생성 종료) listener 배치,
# 생성이 모두 끝나면 stalker 배치. stalker 배치는 Pod 에서 listener 배치가 끝난 뒤 시작한다(GPU 한 장).
set -u
IP=$1; PORT=$2; GENLOG=$3
SSH="ssh -o ServerAliveInterval=30 -p $PORT -i $HOME/.ssh/id_ed25519 root@$IP"
RAW=$HOME/data/00_raw/_fsps_exp1
LOGD=/vol/logs/fsps_exp1

upload() {  # $1 = 캐릭터. Pod 쪽 파일 이름은 클립 이름과 같게(<id>.mp4)
  for f in $RAW/$1_*__omni-ff.mp4; do
    id=$(basename $f __omni-ff.mp4)
    rsync -t -e "ssh -p $PORT -i $HOME/.ssh/id_ed25519" $f root@$IP:/vol/data/00_raw/_fsps_exp1/$id.mp4
  done
  echo "$(date +%T) $1 업로드 $(ls $RAW/$1_*__omni-ff.mp4 | wc -l)편"
}

until grep -q -E "\[stalker_walk_A_r1__omni-ff\] 생성 시작|^exit " $GENLOG; do sleep 30; done
upload listener
$SSH "setsid nohup bash $LOGD/run_batch_pod.sh listener > $LOGD/batch_listener.out 2>&1 < /dev/null & sleep 2; echo listener 배치 시작"

until grep -q "^exit " $GENLOG; do sleep 30; done
upload stalker
$SSH "setsid nohup bash -c 'until grep -q \"^# done\" $LOGD/summary_listener.tsv 2>/dev/null; do sleep 30; done; bash $LOGD/run_batch_pod.sh stalker' > $LOGD/batch_stalker.out 2>&1 < /dev/null & sleep 2; echo stalker 배치 예약"

$SSH "until grep -q '^# done' $LOGD/summary_stalker.tsv 2>/dev/null; do sleep 60; done; cat $LOGD/summary_listener.tsv $LOGD/summary_stalker.tsv"
