#!/usr/bin/env python3
"""추가 실험(조건 E)의 프롬프트 시트 24행을 만든다.

  python prompts/build_sheet_e.py

조건 E = 조건 가(A, 고정 부분)에서 제자리 이동 지시만 뺀 것. 다른 문장은 그대로 둔다.
출력: prompts/sheet_24_E.csv · prompts/sheet_24_E.xlsx
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHARS = ["walker", "listener", "stalker"]
ACTIONS = ["walk", "run"]
REPS = [1, 2, 3, 4]
# (원문, 바꾼 문장). 각각 고정 부분에 정확히 한 번 있어야 한다.
EDITS = [
    ("Generate a continuous in-place locomotion cycle facing one constant direction.",
     "Generate a continuous locomotion cycle facing one constant direction."),
    (" Generate in place for engine-driven movement; the hips remain centered while the feet cycle.", ""),
]


def main():
    rows = []
    for ch in CHARS:
        for ac in ACTIONS:
            p = (HERE / "fixed" / f"{ch}_{ac}.txt").read_text(encoding="utf-8").rstrip("\n")
            for old, new in EDITS:
                assert p.count(old) == 1, (ch, ac, old)
                p = p.replace(old, new)
            assert "in place" not in p and "in-place" not in p and "remain centered" not in p, (ch, ac)
            for r in REPS:
                rows.append((f"{ch}_{ac}_E_r{r}", None, p, None))
    assert len(rows) == 24 and len({r[0] for r in rows}) == 24
    with open(HERE / "sheet_24_E.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "ref_image", "prompt", "conti"])
        w.writerows(rows)
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "prompts"
    ws.append(["id", "ref_image", "prompt", "conti"])
    for r in rows:
        ws.append(list(r))
    wb.save(HERE / "sheet_24_E.xlsx")
    print(f"rows {len(rows)} · distinct prompts {len({r[2] for r in rows})}")


if __name__ == "__main__":
    main()
