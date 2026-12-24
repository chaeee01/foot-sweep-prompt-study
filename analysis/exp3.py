#!/usr/bin/env python3
"""실험 3: 사람 판정과 자동 검수의 비교.

사용: python analysis/exp3.py exp3/ratings/rater1.csv [rater2.csv ...] > analysis/exp3.md
입력: 평가 화면이 저장한 CSV (rater, idx, video, dup, answer, sec, at), exp3/key.csv, results/exp1_clips.csv, results/exp2_unity.csv
"""
import collections
import csv
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
E = {r["clip_id"]: r for r in rd(os.path.join(HERE, "..", "results", "exp1_clips.csv"))}
KEY = {r["video"]: r["clip_id"] for r in rd(os.path.join(HERE, "..", "exp3", "key.csv"))}
U = {}
for r in rd(os.path.join(HERE, "..", "results", "exp2_unity.csv")):
    U[r["clip_id"]] = (float(r["vstar"]), int(r["frames"]) / float(r["fps"]))
CELL = 0.25                                   # 평가 영상 바닥 격자 한 칸 (유닛)
VERD = [("PASS", "통과"), ("CHECK", "확인 필요"), ("FAIL", "실패")]
ACT = {"run": "달리기", "walk": "걷기"}


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


raters = []
for p in sys.argv[1:]:
    rows = rd(p)
    first = {r["video"]: r["answer"] for r in rows if r["dup"] == "0"}
    second = {r["video"]: r["answer"] for r in rows if r["dup"] == "1"}
    raters.append((os.path.splitext(os.path.basename(p))[0], {KEY[v]: a for v, a in first.items()},
                   [(first[v], a) for v, a in second.items()], rows))

print("# 실험 3: 사람 판정과 자동 검수\n")
print("평가자는 조건을 모르는 상태에서 영상 96편(같은 영상 6편을 한 번 더 넣어 102번)을 무작위 순서로 보고 "
      "\"게임에서 이동 동작으로 쓸 수 있는가\"에 사용 가능 / 사용 불가로 답했습니다. "
      "영상은 캐릭터를 `v*`로 이동시키고 같은 속도로 따라가는 옆 카메라로 찍은 것입니다.\n")
for name, ans, dups, rows in raters:
    n = len(ans); use = sum(a == "usable" for a in ans.values())
    print(f"## {name}\n")
    print(f"- 판정한 영상 {n}편: 사용 가능 {use}편, 사용 불가 {n - use}편")
    print(f"- 한 편에 쓴 시간(중앙값) {st.median(float(r['sec']) for r in rows):.1f}초")
    print(f"- 두 번 본 6편 가운데 같은 답 {sum(a == b for a, b in dups)}편\n")
    print("### 자동 검수 등급과의 교차표\n")
    print("| 자동 검수 | 사용 가능 | 사용 불가 | 사용 가능 비율 |\n|---|---|---|---|")
    for v, vn in VERD:
        cs = [c for c in ans if E[c]["g4_verdict"] == v]; u = sum(ans[c] == "usable" for c in cs)
        print(f"| {vn} | {u} | {len(cs) - u} | {u / len(cs):.2f} |" if cs else f"| {vn} | 0 | 0 | |")
    print("\n### 동작별\n")
    print("| 동작 | 자동 검수 | 사용 가능 | 사용 불가 |\n|---|---|---|---|")
    for a, an in ACT.items():
        for v, vn in VERD:
            cs = [c for c in ans if E[c]["g4_verdict"] == v and E[c]["action"] == a]
            if cs:
                u = sum(ans[c] == "usable" for c in cs); print(f"| {an} | {vn} | {u} | {len(cs) - u} |")
    print("\n### 프롬프트 조건별 사용 가능 편수 (조건당 12편)\n")
    print("| 동작 | A | B | C | D |\n|---|---|---|---|---|")
    for a, an in ACT.items():
        print(f"| {an} | " + " | ".join(str(sum(ans[c] == "usable" for c in ans if E[c]["action"] == a and E[c]["cond"] == k)) for k in "ABCD") + " |")
    print("\n### 발 쓸기 속도와 사람 판정\n")
    S = {c: float(E[c]["sweep_worst"]) for c in ans}
    for lab, key in (("사용 가능", "usable"), ("사용 불가", "not_usable")):
        v = sorted(S[c] for c in ans if ans[c] == key)
        if v:
            print(f"- {lab} {len(v)}편: 발 쓸기 속도 중앙값 {st.median(v):.3f}, 범위 {v[0]:.3f} ~ {v[-1]:.3f}")
    # 사람 판정을 가장 잘 가르는 문턱 (발 쓸기 속도 ≤ 문턱이면 사용 가능이라고 볼 때)
    best = max(((sum((S[c] <= t) == (ans[c] == "usable") for c in ans), t) for t in sorted(set(S.values()))), key=lambda z: (z[0], z[1]))
    print(f"- 사람 판정과 가장 잘 맞는 문턱: 발 쓸기 속도 {best[1]:.3f} 이하를 사용 가능으로 보면 {n}편 중 {best[0]}편이 일치 ({best[0] / n:.2f})")
    for t in (-0.45, -0.20):
        m = sum((S[c] <= t) == (ans[c] == "usable") for c in ans)
        print(f"- 문턱 {t:.2f}: {n}편 중 {m}편 일치 ({m / n:.2f})")
    D = {c: U[c][0] * U[c][1] / CELL for c in ans}
    print("\n### 영상 안에서 캐릭터가 이동한 거리 (격자 칸 수 = `v*` × 영상 길이 ÷ 0.25)\n")
    for lab, key in (("사용 가능", "usable"), ("사용 불가", "not_usable")):
        v = sorted(D[c] for c in ans if ans[c] == key)
        if v:
            print(f"- {lab}: 중앙값 {st.median(v):.1f}칸, 범위 {v[0]:.1f} ~ {v[-1]:.1f}칸")
    odd = sorted(((S[c], c, ans[c]) for c in ans if (S[c] <= best[1]) != (ans[c] == "usable")))
    if odd:
        print("\n### 가장 잘 맞는 문턱과 어긋난 영상\n")
        print("| 클립 | 발 쓸기 속도 | 이동 거리(칸) | 사람 판정 |\n|---|---|---|---|")
        for s, c, a in odd:
            print(f"| `{c}` | {s:.3f} | {D[c]:.1f} | {'사용 가능' if a == 'usable' else '사용 불가'} |")
    print()
if len(raters) >= 2:
    print("## 평가자 간 일치\n")
    print("| 평가자 쌍 | 전체 96편 일치 | 코헨의 카파 | 걷기 48편 일치 | 코헨의 카파 |\n|---|---|---|---|---|")
    for i in range(len(raters)):
        for j in range(i + 1, len(raters)):
            (n1, a1, _, _), (n2, a2, _, _) = raters[i], raters[j]
            out = []
            for cs in (sorted(set(a1) & set(a2)), sorted(c for c in set(a1) & set(a2) if E[c]["action"] == "walk")):
                x = [a1[c] for c in cs]; y = [a2[c] for c in cs]
                out += [str(sum(p == q for p, q in zip(x, y))), f"{kappa(x, y):.2f}"]
            print(f"| {n1} · {n2} | " + " | ".join(out) + " |")
    print("\n### 자동 검수 등급별로 각 평가자가 사용 가능으로 판정한 편수\n")
    print("| 자동 검수 (편수) | " + " | ".join(r[0] for r in raters) + " |\n|---|" + "---|" * len(raters))
    for v, vn in VERD:
        cs = [c for c in raters[0][1] if E[c]["g4_verdict"] == v]
        print(f"| {vn} ({len(cs)}) | " + " | ".join(str(sum(r[1][c] == "usable" for c in cs)) for r in raters) + " |")
else:
    print("평가자가 1명이므로 평가자 간 일치도는 계산하지 않았습니다.")
