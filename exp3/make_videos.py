#!/usr/bin/env python3
"""실험 3: 유니티가 낸 장면 묶음을 평가용 영상으로 만든다.

영상 이름을 v001 … 로 바꿔 조건이 드러나지 않게 하고, 대응표(key.csv)는 평가자에게 주는 폴더 밖에 둔다.
같은 평가자의 일관성을 보려고 6편을 한 번씩 더 넣는다 (씨앗 고정).

사용: python exp3/make_videos.py <유니티 Render 폴더> <평가 묶음 폴더>
  → <묶음>/rate.html, <묶음>/videos/v001.mp4 …, <묶음>/videos/list.js
  → exp3/key.csv  (video, clip_id)
"""
import csv
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
render, pkg = sys.argv[1], sys.argv[2]
clips = sorted(d for d in os.listdir(render) if os.path.isdir(os.path.join(render, d)))
rnd = random.Random(20261207)
order = clips[:]
rnd.shuffle(order)
dup = sorted(rnd.sample(range(len(order)), min(6, len(order))))
os.makedirs(os.path.join(pkg, "videos"), exist_ok=True)
rows = []
for i, c in enumerate(order):
    v = f"v{i + 1:03d}"
    out = os.path.join(pkg, "videos", v + ".mp4")
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(render, c, "f_%04d.jpg"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", out], check=True)
    rows.append((v, c))
with open(os.path.join(pkg, "videos", "list.js"), "w") as f:
    f.write("window.FSPS_VIDEOS = %s;\nwindow.FSPS_DUP = %s;\n" % ([v for v, _ in rows], [rows[i][0] for i in dup]))
shutil.copy(os.path.join(HERE, "rate.html"), os.path.join(pkg, "rate.html"))
with open(os.path.join(HERE, "key.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["video", "clip_id"])
    w.writerows(rows)
print(len(rows), "videos,", len(dup), "duplicates →", pkg)
