#!/usr/bin/env python3
"""실험 1 결과를 영상당 한 줄의 CSV 로 모은다.

읽는 것 (맥북 ~/data 미러, --data 로 바꿀 수 있다):
  00_raw/_fsps_exp1/<id>__omni-ff.params.json   영상 생성 기록
  runs/run_<id>_<일시>/attempts.json             G0 · S2 · S5 게이트 판정
  06_rig/<리그>/motions/<id>/g4/g4_<id>.json     G4 판정 (발 쓸기 · 늘어남 · 바닥)

값은 판정 파일에 적힌 그대로 옮긴다. 다시 계산하지 않는다.
열은 EXPERIMENT_DESIGN.md "기록 항목"을 따른다. 설계의 stretch_count 는 G4 판정 파일의
max05 · max10 (기준을 넘은 변의 수) 두 값으로 나눠 적는다. rater1 · rater2 · note 는 비워 둔다.

사용: python results/collect.py [--data ~/data] [--out results/exp1_clips.csv]
"""
import argparse
import csv
import glob
import json
import os

RIG = {"walker": "walker_walk_02_wfix", "listener": "listener_apose_06_wfixc", "stalker": "stalker_apose_02"}
COLS = ["clip_id", "character", "action", "cond", "rep", "gen_ok", "g0_ok", "s2_gate", "s5_gate", "g4_verdict",
        "sweep_L", "sweep_R", "sweep_worst", "L_contact_frac", "R_contact_frac", "root_disp_fwd_H",
        "ground_first", "ground_last", "stretch_max05", "stretch_max10", "stretch_longest",
        "sweep_verdict", "stretch_verdict", "ground_verdict", "g3_verdict", "s2_tries", "last_stage",
        "rater1", "rater2", "note"]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.expanduser("~/data"))
    ap.add_argument("--sheet", default=os.path.join(here, "..", "prompts", "sheet_96.csv"))
    ap.add_argument("--out", default=os.path.join(here, "exp1_clips.csv"))
    a = ap.parse_args()

    with open(a.sheet, encoding="utf-8-sig") as f:
        ids = [r["id"] for r in csv.DictReader(f)]

    rows = []
    for cid in ids:
        ch, act, cond, rep = cid.split("_")
        row = dict.fromkeys(COLS, "")
        row.update(clip_id=cid, character=ch, action=act, cond=cond, rep=rep[1:])

        raw = os.path.join(a.data, "00_raw", "_fsps_exp1", cid + "__omni-ff")
        if not os.path.exists(raw + ".params.json"):
            rows.append(row)          # 아직 생성하지 않은 영상
            continue
        row["gen_ok"] = int(os.path.exists(raw + ".mp4"))

        runs = sorted(glob.glob(os.path.join(a.data, "runs", f"run_{cid}_*")))
        if runs:
            att = load(os.path.join(runs[-1], "attempts.json"))
            by = {}
            for x in att:
                by.setdefault(x["stage"], []).append(x)
            if "G0" in by:
                row["g0_ok"] = int(by["G0"][-1]["verdict"] == "PASS")
            if "S2" in by:
                row["s2_gate"] = by["S2"][-1]["verdict"]
                row["s2_tries"] = len(by["S2"])
            if "S5" in by:
                row["s5_gate"] = by["S5"][-1]["verdict"]
            if "G3" in by:
                row["g3_verdict"] = by["G3"][-1]["verdict"]
            row["last_stage"] = att[-1]["stage"] if att else ""

        g4p = os.path.join(a.data, "06_rig", RIG[ch], "motions", cid, "g4", f"g4_{cid}.json")
        if os.path.exists(g4p):
            g = load(g4p)
            s, e, gr = g["sweep"], g["edges"], g["ground"]
            row.update(g4_verdict=g["verdict"],
                       sweep_L=s.get("L"), sweep_R=s.get("R"), sweep_worst=s.get("worst"),
                       L_contact_frac=s.get("L_contact_frac"), R_contact_frac=s.get("R_contact_frac"),
                       root_disp_fwd_H=s.get("root_disp_fwd_H"),
                       ground_first=gr.get("first"), ground_last=gr.get("last"),
                       stretch_max05=e.get("max05"), stretch_max10=e.get("max10"), stretch_longest=e.get("longest"),
                       sweep_verdict=s.get("verdict"), stretch_verdict=e.get("verdict"), ground_verdict=gr.get("verdict"))
        rows.append({k: ("" if v is None else v) for k, v in row.items()})

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    done = sum(1 for r in rows if r["g4_verdict"])
    print(f"{a.out}: {len(rows)}행, G4 판정 있음 {done}편, 생성됨 {sum(1 for r in rows if r['gen_ok'] != '')}편")


if __name__ == "__main__":
    main()
