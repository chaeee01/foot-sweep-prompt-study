# -*- coding: utf-8 -*-
"""Exp 1 extra checks: standing-intro length and wrist height.

usage: python analysis/exp1_extra.py <contacts_dir> <joints.json> > analysis/exp1_extra.md
  contacts_dir : per-clip JSON from exp2/dump_contacts.py
  joints.json  : output of analysis/dump_joints_blender.py (Blender, baked FBX)
Writes results/exp1_extra.csv.
"""
import collections, csv, glob, json, os, sys
import numpy as np

cdir, jpath = sys.argv[1], sys.argv[2]
rows = {}
for f in sorted(glob.glob(os.path.join(cdir, '*.json'))):
    d = json.load(open(f)); H = d['H']; fps = d['fps']
    P = np.array(d['pelvis_xyz']); sp = []
    for k in ('foot_L_xyz', 'foot_R_xyz'):
        rel = (np.array(d[k]) - P) / H
        v = np.linalg.norm(np.diff(rel, axis=0), axis=1) * fps
        sp.append(np.convolve(v, np.ones(6) / 6, mode='same'))
    s = np.maximum(*sp)
    ref = np.median(s[int(fps * 2):])
    r = {}
    for name, frac in (('intro_s_50', 0.5), ('intro_s_30', 0.3)):
        i = np.where(s > frac * ref)[0]
        r[name] = round((i[0] if len(i) else len(s)) / fps, 3)
    rows[d['clip']] = r
J = json.load(open(jpath))
for clip, v in J.items():
    P = {a: np.array(b)[12:] for a, b in v['pos'].items()}  # after 1 s (every 2nd frame)
    T = P['Neck'][:, 2] - P['Pelvis'][:, 2]
    hl = (P['L_Wrist'][:, 2] - P['Pelvis'][:, 2]) / T
    hr = (P['R_Wrist'][:, 2] - P['Pelvis'][:, 2]) / T
    rows[clip]['wrist_h'] = round(float(np.median((hl + hr) / 2)), 3)
    rows[clip]['both_below_pelvis'] = round(float(np.mean(np.maximum(hl, hr) < 0)), 3)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'exp1_extra.csv')
cols = ['clip_id', 'intro_s_50', 'intro_s_30', 'wrist_h', 'both_below_pelvis']
with open(out, 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(cols)
    for c in sorted(rows):
        w.writerow([c] + [rows[c][k] for k in cols[1:]])

def grp(c):
    ch, act, cond, rep = c.split('_'); return ch, act, cond, ('with' if cond in 'CD' else 'without')
print('# Exp 1 extra checks\n')
print('## Standing intro\n')
print('Intro = time until either foot\'s speed relative to the pelvis (0.25 s moving mean) first exceeds a fraction of that clip\'s median speed after 2 s.\n')
for k in ('intro_s_50', 'intro_s_30'):
    x = np.array([rows[c][k] for c in rows])
    print(f'- {k}: median {np.median(x):.2f} s, max {x.max():.2f} s, longer than 1 s: {(x > 1).sum()} / {len(x)}')
by = collections.Counter(grp(c)[2] for c in rows if rows[c]['intro_s_50'] > 1)
print('- longer than 1 s (50%) by condition:', dict(sorted(by.items())))
by = collections.Counter(grp(c)[1] for c in rows if rows[c]['intro_s_50'] > 1)
print('- by action:', dict(sorted(by.items())))
print('\n## Wrist height (pelvis = 0, neck = 1; median over frames after 1 s, mean of both wrists)\n')
print('| action | character | without contact sentence | with | diff |\n|---|---|---|---|---|')
for act in ('run', 'walk'):
    for ch in ('listener', 'stalker', 'walker', 'all'):
        a = [rows[c]['wrist_h'] for c in rows if grp(c)[1] == act and grp(c)[3] == 'without' and ch in (grp(c)[0], 'all')]
        b = [rows[c]['wrist_h'] for c in rows if grp(c)[1] == act and grp(c)[3] == 'with' and ch in (grp(c)[0], 'all')]
        print(f'| {act} | {ch} | {np.mean(a):.3f} ± {np.std(a, ddof=1):.3f} (n={len(a)}) | {np.mean(b):.3f} ± {np.std(b, ddof=1):.3f} (n={len(b)}) | {np.mean(b) - np.mean(a):+.3f} |')
w = [c for c in rows if grp(c)[1] == 'walk']
print(f'\n- walk clips with both wrists below pelvis height in every frame: {sum(rows[c]["both_below_pelvis"] == 1 for c in w)} / {len(w)}')
print('\n### walker run, per clip\n')
for c in sorted(rows):
    if c.startswith('walker_run'): print(f'- {c}: {rows[c]["wrist_h"]}')
