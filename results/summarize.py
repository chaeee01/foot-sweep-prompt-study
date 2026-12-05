#!/usr/bin/env python3
"""exp1_clips.csv 에서 결과 문서에 넣는 표를 만든다 (마크다운으로 출력).

사용: python results/summarize.py > results/tables.md
"""
import csv
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
R = [x for x in csv.DictReader(open(os.path.join(HERE, "exp1_clips.csv"), encoding="utf-8")) if x["g4_verdict"]]
CH = ["walker", "listener", "stalker"]
ACT = [("run", "달리기"), ("walk", "걷기")]
COND = [("A", "가", "없음", "없음"), ("B", "나", "있음", "없음"), ("C", "다", "없음", "있음"), ("D", "라", "있음", "있음")]


def val(x):
    return float(x["sweep_worst"])


def sel(**kw):
    return [x for x in R if all(x[k] in v for k, v in kw.items())]


def ms(rows):
    v = [val(x) for x in rows]
    return f"{st.mean(v):.3f} ({st.stdev(v):.3f})"


def verdicts(rows):
    v = [x["g4_verdict"] for x in rows]
    return " / ".join(str(v.count(k)) for k in ("PASS", "CHECK", "FAIL"))


def pooled_sd(act):
    """캐릭터 × 조건 칸 안의 반복 간 표준편차를 합친 값 (칸마다 4편)."""
    var = [st.variance([val(x) for x in sel(character=[c], action=[act], cond=[k[0]])]) for c in CH for k in COND]
    return (sum(var) / len(var)) ** 0.5


print(f"처리한 영상 {len(R)}편. 값은 두 발 중 0에 가까운 쪽의 발 쓸기 속도(H/s), 괄호 안은 표준편차.\n")

for act, kact in ACT:
    print(f"### {kact}: 조건별 (조건당 12편)\n")
    print("| 조건 | 부정 지시 | 접지 묘사 | 평균 | 통과 / 확인 필요 / 실패 | " + " | ".join(CH) + " |")
    print("|---|---|---|---|---|" + "---|" * len(CH))
    for k, kk, neg, desc in COND:
        cells = " | ".join(ms(sel(character=[c], action=[act], cond=[k])) for c in CH)
        rows = sel(action=[act], cond=[k])
        print(f"| {kk} | {neg} | {desc} | {ms(rows)} | {verdicts(rows)} | {cells} |")
    print()

print("### 요인별로 묶은 평균\n")
print("| 동작 | 범위 | 접지 묘사 없음 | 접지 묘사 있음 | 차이 | 부정 지시 없음 | 부정 지시 있음 | 차이 |")
print("|---|---|---|---|---|---|---|---|")
for act, kact in ACT:
    for scope in ["전체"] + CH:
        ch = CH if scope == "전체" else [scope]
        d0, d1 = sel(character=ch, action=[act], cond="AB"), sel(character=ch, action=[act], cond="CD")
        n0, n1 = sel(character=ch, action=[act], cond="AC"), sel(character=ch, action=[act], cond="BD")
        dd = st.mean(map(val, d1)) - st.mean(map(val, d0))
        dn = st.mean(map(val, n1)) - st.mean(map(val, n0))
        print(f"| {kact} | {scope} | {ms(d0)} | {ms(d1)} | {dd:+.3f} | {ms(n0)} | {ms(n1)} | {dn:+.3f} |")
print()

print("### 반복 간 표준편차 (캐릭터 × 조건 칸 안, 합친 값)\n")
print("| 동작 | 표준편차 |")
print("|---|---|")
for act, kact in ACT:
    print(f"| {kact} | {pooled_sd(act):.3f} |")
print()

print("### 영상별 값\n")
print("| 캐릭터 | 동작 | 조건 | r1 | r2 | r3 | r4 |")
print("|---|---|---|---|---|---|---|")
for c in CH:
    for act, kact in ACT:
        for k, kk, _, _ in COND:
            rows = sorted(sel(character=[c], action=[act], cond=[k]), key=lambda x: x["rep"])
            print(f"| {c} | {kact} | {kk} | " + " | ".join(f"{val(x):.3f}" for x in rows) + " |")
