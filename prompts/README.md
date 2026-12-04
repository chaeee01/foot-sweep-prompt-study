# 프롬프트 조건

프롬프트는 모든 조건에 공통인 **고정 부분**과 두 개의 **요인 문장**으로 이루어집니다. 조건에 따라 달라지는 것은 요인 문장의 유무뿐입니다.

## 요인 문장

부정 지시:

```
Every foot plants firmly with no sliding.
```

접지 중 움직임 묘사 (달리기):

```
Each foot touches down just in front of the body and, while it is on the ground, is pushed straight back underneath the hips and out behind the body before it lifts again, exactly like running on a moving treadmill belt.
```

접지 중 움직임 묘사 (걷기). 마지막 구절만 다릅니다:

```
Each foot touches down just in front of the body and, while it is on the ground, is pushed straight back underneath the hips and out behind the body before it lifts again, exactly like walking on a moving treadmill belt.
```

두 문장 모두 게임 제작에서 실제로 쓴 문장입니다. 부정 지시는 수정 전 프롬프트에서, 접지 중 움직임 묘사는 수정 후 프롬프트에서 가져왔습니다.

## 조건별 조합

| 조건 | 기호 | 구성 |
|---|---|---|
| 가 (기준) | A | 고정 부분 |
| 나 | B | 고정 부분 + 부정 지시 |
| 다 | C | 고정 부분 + 접지 중 움직임 묘사 |
| 라 | D | 고정 부분 + 부정 지시 + 접지 중 움직임 묘사 |

문장 순서는 항상 고정 부분 → 부정 지시 → 접지 중 움직임 묘사입니다.

## 고정 부분

캐릭터와 동작마다 하나씩 있으며, 네 조건에서 글자 하나 다르지 않게 씁니다.

반드시 들어가는 문장:

```
Plain solid gray studio background.
Only this one figure, alone in the frame.
Fixed camera, no camera movement, no pan, no zoom, no cuts.
The whole body from the top of the head to the soles of the feet stays inside the frame in every frame.
```

넣지 않는 문장:

- 발의 접지나 미끄러짐을 말하는 모든 문장
- 발이 같은 자리에 착지한다는 문장 (`the feet lift and land on the same patch of floor`). 제자리걸음을 지시하는 셈이라 요인 문장의 효과와 섞입니다

## 영상 이름 규칙

```
{캐릭터}_{동작}_{조건 기호}_r{반복 번호}
예: walker_walk_A_r1, stalker_run_D_r4
```

## 예정

캐릭터 3종 × 동작 2종의 고정 부분과, 이를 조합한 96행의 프롬프트 시트를 영상 생성 전에 이 폴더에 올립니다.
