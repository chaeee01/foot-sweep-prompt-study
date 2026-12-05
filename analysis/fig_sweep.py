#!/usr/bin/env python3
"""실험 1 분포 그림: 영상 하나를 점 하나로, 조건별 발 쓸기 속도.

외부 라이브러리 없이 SVG 를 직접 쓴다.
사용: python analysis/fig_sweep.py  →  figures/fig2_sweep_by_condition.svg
"""
import csv
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [x for x in csv.DictReader(open(os.path.join(HERE, "..", "results", "exp1_clips.csv"), encoding="utf-8"))
        if x["g4_verdict"]]
OUT = os.path.join(HERE, "..", "figures", "fig2_sweep_by_condition.svg")

CH = [("walker", "#257de0", "circle"), ("listener", "#f47230", "square"), ("stalker", "#00b894", "triangle")]
COND = [("A", "가", "기준"), ("B", "나", "부정 지시"), ("C", "다", "접지 묘사"), ("D", "라", "둘 다")]
ACT = [("run", "달리기"), ("walk", "걷기")]
PASS, FAIL = -0.45, -0.20
YMIN, YMAX = -0.60, 0.05
INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"

W, H = 860, 492
PL, PT, PW, PH, GAP = 70, 104, 350, 300, 56          # 패널 왼쪽 · 위 · 너비 · 높이 · 패널 간격


def num(v, d):
    return f"{v:.{d}f}".replace("-", "−")


def y(v):
    return PT + (YMAX - v) / (YMAX - YMIN) * PH


def mark(shape, cx, cy, color, r=4.6):
    ring = 'stroke="#ffffff" stroke-width="1.2"'
    if shape == "circle":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{color}" {ring}/>'
    if shape == "square":
        return f'<rect x="{cx - r + 0.4:.1f}" y="{cy - r + 0.4:.1f}" width="{2 * r - 0.8:.1f}" height="{2 * r - 0.8:.1f}" fill="{color}" {ring}/>'
    p = f"{cx:.1f},{cy - r - 0.8:.1f} {cx - r - 0.6:.1f},{cy + r - 0.6:.1f} {cx + r + 0.6:.1f},{cy + r - 0.6:.1f}"
    return f'<polygon points="{p}" fill="{color}" {ring}/>'


s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
     f'font-family="\'Apple SD Gothic Neo\', \'Noto Sans KR\', \'Malgun Gothic\', sans-serif" font-size="12">',
     f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
     f'<text x="{PL}" y="24" font-size="15" font-weight="600" fill="{INK}">프롬프트 조건별 발 쓸기 속도</text>',
     f'<text x="{PL}" y="43" fill="{INK2}">점 하나가 영상 한 편 (조건당 12편). 가로 막대는 조건 평균. 값이 낮을수록 접지 발이 뒤로 빨리 쓸린다.</text>']

# 범례
lx = PL
for name, color, shape in CH:
    s.append(mark(shape, lx + 6, 60, color))
    s.append(f'<text x="{lx + 17}" y="64" fill="{INK}">{name}</text>')
    lx += 30 + 8 * len(name)
s.append(f'<line x1="{lx + 4}" x2="{lx + 26}" y1="60" y2="60" stroke="{INK}" stroke-width="2.5"/>')
s.append(f'<text x="{lx + 32}" y="64" fill="{INK}">조건 평균</text>')

for pi, (act, kact) in enumerate(ACT):
    x0 = PL + pi * (PW + GAP)
    s.append(f'<text x="{x0 + PW / 2}" y="{PT - 10}" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">{kact}</text>')
    # 격자 · 눈금
    t = -0.6
    while t <= 0.001:
        yy = y(t)
        s.append(f'<line x1="{x0}" x2="{x0 + PW}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        if pi == 0:
            s.append(f'<text x="{x0 - 8}" y="{yy + 4:.1f}" text-anchor="end" fill="{INK2}">{num(t, 1)}</text>')
        t = round(t + 0.1, 1)
    # 기준선
    for v, lab in ((PASS, "통과 기준 −0.45 이하"), (FAIL, "실패 기준 −0.20 초과")):
        yy = y(v)
        s.append(f'<line x1="{x0}" x2="{x0 + PW}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{INK2}" stroke-width="1" stroke-dasharray="5 4"/>')
        if pi == 1:
            s.append(f'<text x="{x0 + PW - 4}" y="{yy + (14 if v == PASS else -5):.1f}" text-anchor="end" font-size="11" fill="{INK2}">{lab}</text>')
    s.append(f'<line x1="{x0}" x2="{x0 + PW}" y1="{y(0):.1f}" y2="{y(0):.1f}" stroke="{INK2}" stroke-width="1"/>')
    # 조건별 점
    cw = PW / 4
    for ci, (k, kk, klab) in enumerate(COND):
        cx = x0 + cw * (ci + 0.5)
        vals = []
        for hi, (ch, color, shape) in enumerate(CH):
            rows = sorted((r for r in ROWS if r["action"] == act and r["cond"] == k and r["character"] == ch),
                          key=lambda r: r["rep"])
            for ri, r in enumerate(rows):
                v = float(r["sweep_worst"])
                vals.append(v)
                px = cx + (hi - 1) * 19 + (ri - 1.5) * 2.6        # 캐릭터별 세로줄 + 반복별 작은 어긋남
                s.append(mark(shape, px, y(v), color))
        m = st.mean(vals)
        s.append(f'<line x1="{cx - 34:.1f}" x2="{cx + 34:.1f}" y1="{y(m):.1f}" y2="{y(m):.1f}" stroke="{INK}" stroke-width="2.5"/>')
        s.append(f'<text x="{cx:.1f}" y="{PT + PH + 18}" text-anchor="middle" font-weight="600" fill="{INK}">{kk}</text>')
        s.append(f'<text x="{cx:.1f}" y="{PT + PH + 34}" text-anchor="middle" font-size="11" fill="{INK2}">{klab}</text>')
        s.append(f'<text x="{cx:.1f}" y="{PT + PH + 52}" text-anchor="middle" font-size="11" fill="{INK}">평균 {num(m, 3)}</text>')

s.append(f'<text transform="translate(18 {PT + PH / 2}) rotate(-90)" text-anchor="middle" fill="{INK2}">발 쓸기 속도 (H/s, 두 발 중 0에 가까운 쪽)</text>')
s.append("</svg>")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(s))
print(OUT)
