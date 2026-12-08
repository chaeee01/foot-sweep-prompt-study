#!/usr/bin/env python3
"""추가 실험: 조건 E(제자리 이동 지시를 뺀 조건)와 조건 가(A)의 비교 (마크다운으로 출력).

사용: python analysis/expE.py > analysis/expE.md
읽는 것: results/exp1_clips.csv (조건 A), results/expE_clips.csv (조건 E)
비교는 조건 E가 동작마다 4편씩 있는 캐릭터(walker, listener)로 한다. 나머지는 값만 적는다.
"""
import csv
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")


def read(name):
    with open(os.path.join(RES, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


A = [r for r in read("exp1_clips.csv") if r["cond"] == "A" and r["g4_verdict"]]
E_ALL = read("expE_clips.csv")
E = [r for r in E_ALL if r["g4_verdict"]]
ACT = [("run", "달리기"), ("walk", "걷기")]
SD_REP = {"run": 0.080, "walk": 0.028}      # 실험 1의 반복 간 표준편차 (가설 5의 기준)
PASS, FAIL = -0.45, -0.20


def v(r, k="sweep_worst"):
    return float(r[k])


def grade(x):
    return "통과" if x <= PASS else ("실패" if x > FAIL else "확인 필요")


def sel(rows, **kw):
    return [r for r in rows if all(r[k] in vals for k, vals in kw.items())]


def ms(rows, k="sweep_worst"):
    x = [v(r, k) for r in rows]
    return f"{st.mean(x):.3f} ({st.stdev(x):.3f})" if len(x) > 1 else (f"{x[0]:.3f}" if x else "–")


def grades(rows):
    g = [grade(v(r)) for r in rows]
    return " / ".join(str(g.count(k)) for k in ("통과", "확인 필요", "실패"))


n_gen = sum(1 for r in E_ALL if r["gen_ok"] == "1")
n_fail = [r["clip_id"] for r in E_ALL if r["gen_ok"] == "1" and not r["g4_verdict"]]
full = sorted({r["character"] for r in E}, key=["walker", "listener", "stalker"].index)
full = [c for c in full if all(len(sel(E, character=[c], action=[a])) == 4 for a, _ in ACT)]

print("# 추가 실험: 제자리 이동 지시를 뺀 조건 (조건 E)\n")
print(f"생성한 영상 {n_gen}편, 마지막 검수 단계까지 간 영상 {len(E)}편, 처리 도중 실패 {len(n_fail)}편"
      + (f" ({', '.join(n_fail)})" if n_fail else "") + ".\n")
print(f"비교에 쓴 캐릭터: {', '.join(full)} (조건 E가 동작마다 4편). 값은 발 쓸기 속도 대푯값의 평균 (표준편차).\n")

print("## 조건 가와 조건 E\n")
print("| 동작 | 조건 가 | 조건 E | 차이 (E − 가) | 반복 간 표준편차 | 가: 통과 / 확인 필요 / 실패 | E: 통과 / 확인 필요 / 실패 |")
print("|---|---|---|---|---|---|---|")
for a, ko in ACT:
    ra, re_ = sel(A, action=[a], character=full), sel(E, action=[a], character=full)
    d = st.mean(v(r) for r in re_) - st.mean(v(r) for r in ra)
    print(f"| {ko} | {ms(ra)} | {ms(re_)} | {d:+.3f} | {SD_REP[a]:.3f} | {grades(ra)} | {grades(re_)} |")

print("\n## 캐릭터별\n")
print("| 동작 | 캐릭터 | 조건 가 | 조건 E | 차이 (E − 가) | E 편수 |")
print("|---|---|---|---|---|---|")
for a, ko in ACT:
    for c in ["walker", "listener", "stalker"]:
        ra, re_ = sel(A, action=[a], character=[c]), sel(E, action=[a], character=[c])
        d = f"{st.mean(v(r) for r in re_) - st.mean(v(r) for r in ra):+.3f}" if re_ else "–"
        print(f"| {ko} | {c} | {ms(ra)} | {ms(re_)} | {d} | {len(re_)} |")

print("\n## 골반의 전진 이동량\n")
print("골반이 영상 전체에서 전진 방향으로 움직인 거리(머리–발목 높이 대비). 제자리걸음이면 0에 가깝다.\n")
print("| 동작 | 조건 가: 평균 (표준편차) | 조건 E: 평균 (표준편차) | 조건 E의 최소 ~ 최대 |")
print("|---|---|---|---|")
for a, ko in ACT:
    ra, re_ = sel(A, action=[a], character=full), sel(E, action=[a], character=full)
    x = [v(r, "root_disp_fwd_H") for r in re_]
    print(f"| {ko} | {ms(ra, 'root_disp_fwd_H')} | {ms(re_, 'root_disp_fwd_H')} | {min(x):.3f} ~ {max(x):.3f} |")

print("\n## 영상별 값 (조건 E)\n")
print("| 영상 | 발 쓸기 속도 (왼발, 오른발) | 대푯값 | 등급 | 전진 이동량 | 늘어남 | 바닥 |")
print("|---|---|---|---|---|---|---|")
for r in E:
    print(f"| {r['clip_id']} | {v(r, 'sweep_L'):.3f}, {v(r, 'sweep_R'):.3f} | {v(r):.3f} | {grade(v(r))} | "
          f"{v(r, 'root_disp_fwd_H'):.3f} | {r['stretch_verdict']} | {r['ground_verdict']} |")
