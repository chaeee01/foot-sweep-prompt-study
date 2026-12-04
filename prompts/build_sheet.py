#!/usr/bin/env python3
"""고정 부분 6개와 요인 문장 2개로 96행 프롬프트 시트를 만든다.

  python prompts/build_sheet.py --src <11-02 제작 시트 폴더>   # 고정 부분을 제작 시트에서 다시 뽑는다
  python prompts/build_sheet.py                                 # prompts/fixed/*.txt 로 시트만 다시 만든다

출력: prompts/fixed/<캐릭터>_<동작>.txt (6개) · prompts/sheet_96.xlsx (시트 prompts) · prompts/sheet_96.csv
고정 부분 = 2026-11-02 제작 프롬프트에서 REMOVE 의 문장만 뺀 것. 요인 문장은 ANCHOR 문장 바로 뒤에 넣는다.
"""
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHARS = ["walker", "listener", "stalker"]
ACTIONS = ["walk", "run"]
CONDS = ["A", "B", "C", "D"]          # 가 · 나 · 다 · 라
REPS = [1, 2, 3, 4]
# 제작 시트에서 가져올 행 (walker 걷기는 첫 프레임 문장이 들어간 trial2 의 _b 판)
SOURCE = {
    ("walker", "walk"): ("promptys_omni_walkrun_1102_trial2.xlsx", "walker_walk_01_1102_b"),
    ("walker", "run"): ("promptys_omni_walkrun_1102_b.xlsx", "walker_run_01_1102"),
    ("listener", "walk"): ("promptys_omni_walkrun_1102_b.xlsx", "listener_walk_01_1102"),
    ("listener", "run"): ("promptys_omni_walkrun_1102_b.xlsx", "listener_run_01_1102"),
    ("stalker", "walk"): ("promptys_omni_walkrun_1102_b.xlsx", "stalker_walk_01_1102"),
    ("stalker", "run"): ("promptys_omni_walkrun_1102_b.xlsx", "stalker_run_01_1102"),
}
REMOVE = " Believable weight and foot contact."     # 발 접지를 말하는 문장 — 고정 부분에서 뺀다
# 11-02 에는 생성 스크립트가 끝의 "10 seconds." 를 떼고 보냈다. 지금 스크립트(11-23~)는 떼지 않고 아래 문장이
# 정확히 1회 있는지 검사하므로, 끝의 길이 표기를 이 문장으로 바꾼다. 모든 조건에 똑같이 들어간다.
LEN_OLD, LEN_NEW = " 10 seconds.", " Requested clip length: 10 seconds."
ANCHOR = "the hips remain centered while the feet cycle."   # 제작 때 접지 묘사 문장을 넣은 자리
NEG = "Every foot plants firmly with no sliding."
DESC = {
    "run": ("Each foot touches down just in front of the body and, while it is on the ground, is pushed straight back "
            "underneath the hips and out behind the body before it lifts again, exactly like running on a moving treadmill "
            "belt; the trailing leg extends far back at the end of every stride."),
    "walk": ("Each foot touches down just in front of the body and, while it is on the ground, is pushed straight back "
             "underneath the hips and out behind the body before it lifts again, exactly like walking on a moving treadmill "
             "belt; the trailing leg extends back at the end of every stride."),
}


def extract(src):
    import openpyxl
    cache = {}
    for (ch, ac), (fname, rid) in SOURCE.items():
        if fname not in cache:
            ws = openpyxl.load_workbook(src / fname, read_only=True)["prompts"]
            rows = list(ws.iter_rows(values_only=True))
            col = rows[0].index("prompt")
            cache[fname] = {r[0]: r[col] for r in rows[1:] if r and r[0]}
        p = cache[fname][rid]
        assert p.count(REMOVE) == 1 and p.count(ANCHOR) == 1, (ch, ac)
        p = p.replace(REMOVE, "")
        assert p.endswith(LEN_OLD) and p.count(LEN_NEW) == 0, (ch, ac)
        p = p[: -len(LEN_OLD)] + LEN_NEW
        (HERE / "fixed" / f"{ch}_{ac}.txt").write_text(p + "\n", encoding="utf-8")


def compose(fixed, action, cond):
    add = []
    if cond in ("B", "D"):
        add.append(NEG)
    if cond in ("C", "D"):
        add.append(DESC[action])
    if not add:
        return fixed
    assert fixed.count(ANCHOR) == 1
    return fixed.replace(ANCHOR, ANCHOR + " " + " ".join(add))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, help="11-02 제작 시트(xlsx)가 있는 폴더. 주면 fixed/*.txt 를 다시 뽑는다")
    a = ap.parse_args()
    (HERE / "fixed").mkdir(exist_ok=True)
    if a.src:
        extract(a.src.expanduser())
    rows = []
    for ch in CHARS:
        for ac in ACTIONS:
            fixed = (HERE / "fixed" / f"{ch}_{ac}.txt").read_text(encoding="utf-8").rstrip("\n")
            for c in CONDS:
                p = compose(fixed, ac, c)
                for r in REPS:
                    rows.append((f"{ch}_{ac}_{c}_r{r}", None, p, None))
    assert len(rows) == 96 and len({r[0] for r in rows}) == 96
    with open(HERE / "sheet_96.csv", "w", newline="", encoding="utf-8") as f:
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
    wb.save(HERE / "sheet_96.xlsx")
    print(f"rows {len(rows)} · distinct prompts {len({r[2] for r in rows})}")


if __name__ == "__main__":
    main()
