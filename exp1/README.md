# 실험 1과 추가 실험(조건 E)의 생성 · 처리 스크립트

영상을 생성하고 [Video2UnityAvatar-Pipeline](https://github.com/chaeee01/Video2UnityAvatar-Pipeline)(커밋 `90ee10c`)의 동작 처리 과정에 넣을 때 쓴 스크립트와 설정입니다. 측정값을 계산하는 코드는 파이프라인 저장소에 있고 여기에는 없습니다.

| 파일 | 내용 | 실행한 곳 |
|---|---|---|
| `make_setup.py` | 실험용 캐릭터 폴더(`<캐릭터>_fsps`)의 설정 파일을 만드는 스크립트 | 맥북 |
| `06_rig/<캐릭터>_fsps/character.json` | 제작 캐릭터의 리그를 그대로 가리키는 설정 | – |
| `06_rig/<캐릭터>_fsps/clip_roles.json` | 영상별 역할표. 캐릭터당 40편(조건 A ~ E), 모두 `role = move`, `ground_align = true` | – |
| `feed_pod.sh` | 생성이 캐릭터 단위로 끝나는 대로 영상을 처리 서버에 올리고 일괄 처리를 거는 스크립트 | 맥북 |
| `run_batch_pod.sh` | 한 캐릭터의 영상을 순서대로 동작 처리 과정에 넣는 스크립트. 실패해도 다음 영상으로 넘어가고, 이미 처리한 영상은 건너뜁니다 | 처리 서버 |
| `resume_pod_E.sh` | 조건 E에서 굽기와 마지막 검수 단계를 이어서 돌린 스크립트 | 처리 서버 |

## 순서

1. **생성** (맥북, 파이프라인 저장소에서). 시트는 `../prompts/sheet_96.xlsx`, 조건 E는 `../prompts/sheet_24_E.xlsx`입니다.

   ```
   python scripts/gen_veo_batch.py --xlsx <시트.xlsx> --refs <참조 그림 폴더> --out <영상 폴더> --model omni --daily-cap <편수>
   ```

2. **설정 준비**: `python make_setup.py`로 만든 `06_rig/<캐릭터>_fsps/`를 처리 서버의 데이터 폴더(`06_rig/`)에 올립니다.
3. **처리**: 영상을 `<영상 이름>.mp4`로 올리고 `bash run_batch_pod.sh <캐릭터>`를 실행합니다. 결과 요약은 `summary_<캐릭터>.tsv`에 한 줄씩 남습니다.
4. **값 모으기**: 처리 결과를 내려받아 `python ../results/collect.py --sheet <시트.csv> --out <결과.csv>`를 실행합니다.

## 알아 둘 것

- 종료 코드 2는 오류가 아니라 사람 확인 단계나 검수 판정에서 멈춘 정상 종료입니다.
- 리그 파일(`transferred.blend`), 참조 그림, 생성한 영상은 이 저장소에 없습니다. 게임 제작 자산이거나 용량이 큽니다. 따라서 이 스크립트만으로 실험을 처음부터 다시 돌릴 수는 없습니다.
- 처리 서버는 켤 때마다 환경이 초기화되어, 신체 모델 경로 연결과 일부 패키지 설치를 다시 해야 했습니다. 조건 E의 walker 달리기 4편은 이 설정이 빠져 한 번 실패했고, 같은 영상으로 다시 처리했습니다(`../EXPERIMENT_DESIGN.md` 변경 기록).
- 생성 서비스의 인증 키와 처리 서버의 주소는 스크립트에 들어 있지 않습니다. 주소는 실행할 때 인자로 줍니다.
