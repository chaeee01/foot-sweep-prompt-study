# 프롬프트 조건

프롬프트는 모든 조건에 공통인 **고정 부분**과 두 개의 **요인 문장**으로 이루어집니다. 조건에 따라 달라지는 것은 요인 문장의 유무뿐입니다.

| 파일 | 내용 |
|---|---|
| `fixed/<캐릭터>_<동작>.txt` | 고정 부분 6개 |
| `sheet_96.csv` · `sheet_96.xlsx` | 영상 96편의 프롬프트 전문 (서로 다른 프롬프트는 24개, 각각 4회 반복) |
| `build_sheet.py` | 고정 부분과 요인 문장으로 시트를 만드는 스크립트 |

## 고정 부분

게임 제작(2026-11-02)에서 같은 영상 생성 모델로 걷기 · 달리기를 만들 때 쓴 프롬프트를 그대로 가져오고, 두 곳만 바꿨습니다.

| 바꾼 곳 | 내용 | 이유 |
|---|---|---|
| 뺀 문장 | `Believable weight and foot contact.` | 발 접지를 말하는 문장이라 요인 문장의 효과와 섞임 |
| 길이 표기 | 끝의 `10 seconds.` → `Requested clip length: 10 seconds.` | 생성 스크립트가 11-23부터 이 문장이 정확히 한 번 있는지 검사함. 모든 조건에 똑같이 들어감 |

고정 부분에는 다음 내용이 그대로 남아 있습니다. 네 조건 모두에 똑같이 들어가므로 조건 간 비교에는 영향을 주지 않지만, 결과를 읽을 때 알아야 하는 전제입니다.

- 고정 카메라, 단색 회색 배경, 전신 노출, 인물 한 명
- 제자리 이동: `Generate in place for engine-driven movement; the hips remain centered while the feet cycle.` 화면이 고정되어 있어 인물이 화면 안에 머물러야 하고, 발 쓸기 속도는 골반 기준으로 재므로 제자리 이동이 측정을 막지 않습니다
- 목표 이동 속도: 걷기 2.5, 달리기 4 유닛/초에 보폭과 걸음 수를 맞추라는 문단
- 캐릭터별 체형 묘사와 동작 묘사 (걷기는 `Use loose, compact alternating steps.`, 달리기는 두 손을 가슴 높이로 내미는 자세)

## 요인 문장

부정 지시 (조건 나, 라):

```
Every foot plants firmly with no sliding.
```

접지 중 움직임 묘사 (조건 다, 라). 달리기:

```
Each foot touches down just in front of the body and, while it is on the ground, is pushed straight back underneath the hips and out behind the body before it lifts again, exactly like running on a moving treadmill belt; the trailing leg extends far back at the end of every stride.
```

걷기. `running`이 `walking`으로, `far back`이 `back`으로 바뀝니다:

```
Each foot touches down just in front of the body and, while it is on the ground, is pushed straight back underneath the hips and out behind the body before it lifts again, exactly like walking on a moving treadmill belt; the trailing leg extends back at the end of every stride.
```

문장의 출처는 다음과 같습니다.

- 접지 중 움직임 묘사는 제작에서 쓴 문장 그대로입니다. 넣는 자리도 제작 때와 같습니다 (`the hips remain centered while the feet cycle.` 바로 뒤).
- 부정 지시는 더 이전 프롬프트(2026-10-17, 다른 영상 생성 모델)에 있던 구절 `every foot planting firmly with no sliding`을 독립된 문장으로 옮긴 것입니다. 원래 문장 그대로는 아닙니다.

## 조건별 조합

| 조건 | 기호 | 구성 |
|---|---|---|
| 가 (기준) | A | 고정 부분 |
| 나 | B | 고정 부분 + 부정 지시 |
| 다 | C | 고정 부분 + 접지 중 움직임 묘사 |
| 라 | D | 고정 부분 + 부정 지시 + 접지 중 움직임 묘사 |

두 문장을 모두 넣을 때의 순서는 부정 지시 → 접지 중 움직임 묘사입니다.

조건 가와 다는 제작 때의 프롬프트와 뺀 문장 하나만 다릅니다. 출발점이 된 stalker의 관찰(달리기 −0.261 → −0.573, 걷기 −0.079 → −0.145)이 바로 이 두 조건의 한 편씩에 해당합니다.

## 영상 이름 규칙

```
{캐릭터}_{동작}_{조건 기호}_r{반복 번호}
예: walker_walk_A_r1, stalker_run_D_r4
```

## 생성 전 점검 (2026-12-04)

- 토큰 수: 최소 314, 최대 389 (한도 1,024)
- 요청 설정: `gemini-omni-1.1-flash`, 시작 프레임 방식, 9:16, 1080p. 참조 그림은 제작 때와 같은 파일

## 시트를 다시 만들 때

```
python prompts/build_sheet.py
```

`--src`에 제작 시트 폴더를 주면 고정 부분까지 다시 뽑습니다. 제작 시트는 이 저장소에 없습니다.
