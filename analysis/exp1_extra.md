# Exp 1 extra checks

## Standing intro

Intro = time until either foot's speed relative to the pelvis (0.25 s moving mean) first exceeds a fraction of that clip's median speed after 2 s.

- intro_s_50: median 0.67 s, max 1.92 s, longer than 1 s: 11 / 96
- intro_s_30: median 0.44 s, max 1.46 s, longer than 1 s: 2 / 96
- longer than 1 s (50%) by condition: {'A': 5, 'B': 2, 'C': 1, 'D': 3}
- by action: {'run': 8, 'walk': 3}

## Wrist height (pelvis = 0, neck = 1; median over frames after 1 s, mean of both wrists)

| action | character | without contact sentence | with | diff |
|---|---|---|---|---|
| run | listener | 0.402 ± 0.093 (n=8) | 0.414 ± 0.037 (n=8) | +0.012 |
| run | stalker | 0.300 ± 0.042 (n=8) | 0.321 ± 0.071 (n=8) | +0.021 |
| run | walker | 0.324 ± 0.052 (n=8) | 0.203 ± 0.136 (n=8) | -0.121 |
| run | all | 0.342 ± 0.078 (n=24) | 0.313 ± 0.124 (n=24) | -0.029 |
| walk | listener | -0.041 ± 0.003 (n=8) | -0.040 ± 0.004 (n=8) | +0.001 |
| walk | stalker | -0.147 ± 0.001 (n=8) | -0.144 ± 0.004 (n=8) | +0.003 |
| walk | walker | -0.138 ± 0.001 (n=8) | -0.134 ± 0.003 (n=8) | +0.004 |
| walk | all | -0.109 ± 0.049 (n=24) | -0.106 ± 0.048 (n=24) | +0.003 |

- walk clips with both wrists below pelvis height in every frame: 33 / 48

### walker run, per clip

- walker_run_A_r1: 0.328
- walker_run_A_r2: 0.37
- walker_run_A_r3: 0.257
- walker_run_A_r4: 0.333
- walker_run_B_r1: 0.414
- walker_run_B_r2: 0.264
- walker_run_B_r3: 0.298
- walker_run_B_r4: 0.327
- walker_run_C_r1: 0.27
- walker_run_C_r2: 0.286
- walker_run_C_r3: 0.176
- walker_run_C_r4: 0.328
- walker_run_D_r1: 0.125
- walker_run_D_r2: -0.093
- walker_run_D_r3: 0.278
- walker_run_D_r4: 0.252
