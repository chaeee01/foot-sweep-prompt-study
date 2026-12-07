#!/usr/bin/env python3
"""실험 2: 유니티 이동 속도에 따른 접지 발의 미끄러짐.

results/exp2_unity.csv (exp2/unity/FootSlipSweep.cs 의 출력) 를 읽어 표와 그림을 만든다.
사용: python analysis/exp2.py > analysis/exp2.md   →  figures/fig3_slip_by_speed.svg
"""
import collections
import csv
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: list(csv.DictReader(open(os.path.join(HERE, "..", "results", p), encoding="utf-8")))
E = {r["clip_id"]: r for r in rd("exp1_clips.csv")}
U = rd("exp2_unity.csv")
KS = [0, 0.5, 0.75, 1, 1.25, 1.5]
C = collections.defaultdict(dict)
for r in U:
    C[r["clip_id"]][(r["foot"], float(r["k"]))] = float(r["slip_median_H"])
# 미리 정한 6편 (EXPERIMENT_DESIGN.md 변경 기록 2026-12-07)
SEL = [("walker_run_C_r4", "높음"), ("stalker_run_C_r3", "높음"), ("stalker_run_C_r2", "중간"),
       ("stalker_walk_C_r4", "중간"), ("listener_run_B_r3", "낮음"), ("walker_walk_A_r1", "낮음")]


def feet(c):
    w = "L" if float(E[c]["sweep_L"]) >= float(E[c]["sweep_R"]) else "R"       # 0에 가까운 쪽이 대푯값
    return w, ("R" if w == "L" else "L")


def curve(c, f):
    return [C[c][(f, k)] for k in KS]


def argmin(v):
    return KS[min(range(len(KS)), key=lambda i: v[i])]


def kfmt(k):
    return f"{k:g}"


print("# 실험 2: 유니티 이동 속도 검증\n")
print("측정값은 접지 프레임에서 발 관절의 세계 좌표계 수평 속도의 중앙값을 키(머리–발목 높이)로 나눈 것입니다. "
      "이동 속도는 `v*`(= |발 쓸기 속도 대푯값| × 유니티에서 읽은 머리–발목 높이)의 배수입니다. "
      "접지 프레임은 Blender 판정을 그대로 내보낸 것을 썼습니다.\n")
d = max(max(abs(float(r["unity_sweep_L"]) - float(E[r["clip_id"]]["sweep_L"])),
            abs(float(r["unity_sweep_R"]) - float(E[r["clip_id"]]["sweep_R"]))) for r in U)
print(f"확인: 유니티에서 다시 계산한 발 쓸기 속도와 Blender 판정값의 차이는 96편에서 최대 {d:.3f}입니다.\n")

print("## 미리 정한 6편 (대푯값 쪽 발)\n")
print("| 구분 | 클립 | 발 쓸기 속도 | " + " | ".join(kfmt(k) + "배" for k in KS) + " | 최소인 배수 | 1배 ÷ 0배 |")
print("|---|---|---|" + "---|" * len(KS) + "---|---|")
for c, g in SEL:
    v = curve(c, feet(c)[0])
    cells = " | ".join(("**%.3f**" if x == min(v) else "%.3f") % x for x in v)
    print(f"| {g} | `{c}` | {E[c]['sweep_worst']} | {cells} | {kfmt(argmin(v))} | {v[3] / v[0]:.2f} |")
print("\n다른 쪽 발:\n")
print("| 클립 | " + " | ".join(kfmt(k) + "배" for k in KS) + " | 최소인 배수 |")
print("|---|" + "---|" * len(KS) + "---|")
for c, g in SEL:
    v = curve(c, feet(c)[1])
    print(f"| `{c}` | " + " | ".join(("**%.3f**" if x == min(v) else "%.3f") % x for x in v) + f" | {kfmt(argmin(v))} |")

print("\n## 96편 전체: 미끄러짐이 최소인 배수 (편수)\n")
print("설계에는 6편만 있었으나 내보내기를 96편에 했으므로 같은 측정을 전부에 했습니다. "
      "발 쓸기 속도가 0에 가까운 영상은 `v*`도 0에 가까워 배수를 바꿔도 속도가 거의 같으므로 따로 나눴습니다.\n")
print("| 범위 | 편수 | 발 | " + " | ".join(kfmt(k) + "배" for k in KS) + " | 1배 ÷ 0배 (중앙값) |")
print("|---|---|---|" + "---|" * len(KS) + "---|")
groups = [("전체", lambda e: True), ("대푯값 절댓값 0.10 이상", lambda e: abs(float(e["sweep_worst"])) >= 0.10),
          ("대푯값 절댓값 0.10 미만", lambda e: abs(float(e["sweep_worst"])) < 0.10),
          ("달리기", lambda e: e["action"] == "run"), ("걷기", lambda e: e["action"] == "walk")]
for name, flt in groups:
    cs = [c for c in C if flt(E[c])]
    for fi, fname in ((0, "대푯값 쪽"), (1, "다른 쪽")):
        cnt = collections.Counter(argmin(curve(c, feet(c)[fi])) for c in cs)
        ratio = st.median(curve(c, feet(c)[fi])[3] / curve(c, feet(c)[fi])[0] for c in cs if curve(c, feet(c)[fi])[0] > 0)
        print(f"| {name} | {len(cs)} | {fname} | " + " | ".join(str(cnt.get(k, 0)) for k in KS) + f" | {ratio:.2f} |")

# ---- 그림 3 ----
W, H = 640, 420
PL, PT, PW, PH = 64, 70, 430, 280
YMAX = 0.6
INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
COL = {"높음": "#257de0", "중간": "#f47230", "낮음": "#00b894"}
x = lambda k: PL + k / 1.5 * PW
y = lambda v: PT + (1 - v / YMAX) * PH
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
     f'font-family="\'Apple SD Gothic Neo\', \'Noto Sans KR\', \'Malgun Gothic\', sans-serif" font-size="12">',
     f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
     f'<text x="{PL}" y="24" font-size="15" font-weight="600" fill="{INK}">유니티 이동 속도에 따른 접지 발의 미끄러짐</text>',
     f'<text x="{PL}" y="43" fill="{INK2}">미리 정한 6편, 대푯값 쪽 발. 큰 점은 각 곡선의 최소. 실선은 달리기, 점선은 걷기.</text>']
for t in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
    s.append(f'<line x1="{PL}" x2="{PL + PW}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="{GRID if t else INK2}" stroke-width="1"/>')
    s.append(f'<text x="{PL - 8}" y="{y(t) + 4:.1f}" text-anchor="end" fill="{INK2}">{t:.1f}</text>')
for k in KS:
    s.append(f'<text x="{x(k):.1f}" y="{PT + PH + 18}" text-anchor="middle" fill="{INK2}">{kfmt(k)}</text>')
s.append(f'<line x1="{x(1):.1f}" x2="{x(1):.1f}" y1="{PT}" y2="{PT + PH}" stroke="{INK2}" stroke-width="1" stroke-dasharray="5 4"/>')
s.append(f'<text x="{x(1) + 5:.1f}" y="{PT + 12}" font-size="11" fill="{INK2}">v*</text>')
labels = []
for c, g in SEL:
    v = curve(c, feet(c)[0])
    dash = ' stroke-dasharray="6 4"' if E[c]["action"] == "walk" else ""
    pts = " ".join(f"{x(k):.1f},{y(val):.1f}" for k, val in zip(KS, v))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{COL[g]}" stroke-width="2"{dash}/>')
    for k, val in zip(KS, v):
        r = 5.5 if val == min(v) else 3
        s.append(f'<circle cx="{x(k):.1f}" cy="{y(val):.1f}" r="{r}" fill="{COL[g]}" stroke="#ffffff" stroke-width="1.5"/>')
    labels.append([y(v[-1]), f"{c} ({E[c]['sweep_worst'].replace('-', '−')})"])
labels.sort()
for i in range(1, len(labels)):                       # 겹치는 이름표를 아래로 민다
    labels[i][0] = max(labels[i][0], labels[i - 1][0] + 14)
for yy, lab in labels:
    s.append(f'<text x="{PL + PW + 10}" y="{yy + 4:.1f}" font-size="11" fill="{INK}">{lab}</text>')
lx = PL
for g in ("높음", "중간", "낮음"):
    s.append(f'<line x1="{lx}" x2="{lx + 18}" y1="58" y2="58" stroke="{COL[g]}" stroke-width="2.5"/>')
    s.append(f'<text x="{lx + 24}" y="62" fill="{INK}">발 쓸기 속도 {g}</text>')
    lx += 124
s.append(f'<text x="{PL + PW / 2}" y="{PT + PH + 40}" text-anchor="middle" fill="{INK2}">이동 속도 (v*의 배수)</text>')
s.append(f'<text transform="translate(18 {PT + PH / 2}) rotate(-90)" text-anchor="middle" fill="{INK2}">접지 발의 수평 속도 중앙값 (H/s)</text>')
s.append("</svg>")
with open(os.path.join(HERE, "..", "figures", "fig3_slip_by_speed.svg"), "w", encoding="utf-8") as f:
    f.write("\n".join(s))
