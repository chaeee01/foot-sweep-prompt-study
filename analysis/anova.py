#!/usr/bin/env python3
"""실험 1: 캐릭터를 구획으로 둔 이원 분산분석 (동작별).

모형: sweep_worst = 캐릭터(구획) + 부정 지시 + 접지 묘사 + 부정 지시 × 접지 묘사 + 오차
균형 설계(칸마다 4편)라 제곱합을 직접 계산한다. numpy 와 scipy 만 쓴다.
설계 문서대로 p값보다 평균 차이와 편차를 중심으로 읽는다. 효과 크기도 함께 낸다.

사용: python analysis/anova.py > analysis/anova.md
"""
import csv
import os

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [x for x in csv.DictReader(open(os.path.join(HERE, "..", "results", "exp1_clips.csv"), encoding="utf-8"))
        if x["g4_verdict"]]
CH = ["walker", "listener", "stalker"]
NEG = {"A": 0, "B": 1, "C": 0, "D": 1}
DESC = {"A": 0, "B": 0, "C": 1, "D": 1}


def table(act):
    # y[캐릭터, 부정 지시, 접지 묘사, 반복]
    y = np.full((3, 2, 2, 4), np.nan)
    for x in ROWS:
        if x["action"] == act:
            y[CH.index(x["character"]), NEG[x["cond"]], DESC[x["cond"]], int(x["rep"]) - 1] = float(x["sweep_worst"])
    assert not np.isnan(y).any()
    n = y.size
    g = y.mean()
    ss_tot = ((y - g) ** 2).sum()
    ss_blk = 16 * ((y.mean(axis=(1, 2, 3)) - g) ** 2).sum()
    m_neg, m_desc = y.mean(axis=(0, 2, 3)), y.mean(axis=(0, 1, 3))
    ss_neg = 24 * ((m_neg - g) ** 2).sum()
    ss_desc = 24 * ((m_desc - g) ** 2).sum()
    m_cell = y.mean(axis=(0, 3))                                   # [부정 지시, 접지 묘사]
    ss_int = 12 * ((m_cell - m_neg[:, None] - m_desc[None, :] + g) ** 2).sum()
    ss_err = ss_tot - ss_blk - ss_neg - ss_desc - ss_int
    df_err = n - 1 - 2 - 1 - 1 - 1
    ms_err = ss_err / df_err
    out = []
    for name, ss, df in (("캐릭터 (구획)", ss_blk, 2), ("부정 지시", ss_neg, 1), ("접지 묘사", ss_desc, 1),
                         ("부정 지시 × 접지 묘사", ss_int, 1)):
        f = (ss / df) / ms_err
        p = stats.f.sf(f, df, df_err)
        out.append((name, ss, df, f, p, ss / (ss + ss_err)))
    sd = ms_err ** 0.5
    eff = {"부정 지시": m_neg[1] - m_neg[0], "접지 묘사": m_desc[1] - m_desc[0]}
    tcrit = stats.t.ppf(0.975, df_err)
    se = sd * (2 / 24) ** 0.5
    return out, ss_err, df_err, ss_tot, sd, eff, tcrit * se, m_cell


def fmt_p(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


print("# 실험 1 분산분석\n")
print("모형: 발 쓸기 속도(나쁜 쪽) = 캐릭터(구획) + 부정 지시 + 접지 묘사 + 부정 지시 × 접지 묘사 + 오차. "
      "동작별로 48편씩 따로 분석했습니다. 효과 크기는 부분 에타 제곱입니다.\n")
for act, kact in (("run", "달리기"), ("walk", "걷기")):
    out, ss_err, df_err, ss_tot, sd, eff, half, m_cell = table(act)
    print(f"## {kact}\n")
    print("| 요인 | 제곱합 | 자유도 | F | p | 부분 에타 제곱 |")
    print("|---|---|---|---|---|---|")
    for name, ss, df, f, p, eta in out:
        print(f"| {name} | {ss:.4f} | {df} | {f:.2f} | {fmt_p(p)} | {eta:.3f} |")
    print(f"| 오차 | {ss_err:.4f} | {df_err} | | | |")
    print(f"| 전체 | {ss_tot:.4f} | 47 | | | |")
    print()
    print("| 요인 | 평균 차이 (있음 − 없음) | 95% 신뢰구간 | 오차 표준편차 대비 |")
    print("|---|---|---|---|")
    for k, d in eff.items():
        print(f"| {k} | {d:+.3f} | {d - half:+.3f} ~ {d + half:+.3f} | {d / sd:+.2f} |")
    print(f"\n오차 표준편차 {sd:.3f}. 칸 평균(부정 지시 없음/있음 × 접지 묘사 없음/있음): "
          f"{m_cell[0, 0]:.3f}, {m_cell[1, 0]:.3f}, {m_cell[0, 1]:.3f}, {m_cell[1, 1]:.3f} (가, 나, 다, 라)\n")
