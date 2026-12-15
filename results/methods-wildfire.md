# Methods and ablations: wildfire

Drone swarm (6 drones, 16x16 forest). Base: independent DQN that first learns from the nearest-fire rule.

Variants against **wildfire-imitate** (5 seeds): mean [95% CI] and difference from wildfire-imitate [95% CI], p-value.

| variant | seeds | forest_saved_pct | diff | peak_fire_cells | diff |
| :-- | --: | --: | --: | --: | --: |
| wildfire | 5 | 78.05 [71.54, 83.74] | -9.15 [-14.94, -4.10], p=<0.001 | 14.78 [12.14, 17.82] | 3.26 [1.21, 5.72], p=0.002 |
| wildfire-imitate | 5 | 87.20 [82.26, 90.94] | – | 11.53 [9.43, 14.01] | – |
| wildfire-imitate-qmix | 5 | 86.28 [82.74, 89.42] | -0.93 [-4.25, 3.06], p=0.569 | 11.55 [9.81, 13.46] | 0.02 [-1.56, 1.36], p=0.933 |
| wildfire-mappo | 5 | 72.86 [65.15, 80.04] | -14.34 [-21.32, -7.48], p=<0.001 | 16.39 [13.33, 19.46] | 4.86 [2.40, 7.34], p=<0.001 |
| wildfire-imitate-messages | 5 | 82.61 [78.26, 86.55] | -4.60 [-8.28, -0.72], p=0.022 | 13.27 [11.01, 15.76] | 1.74 [0.02, 3.49], p=0.046 |
| wildfire-imitate-pads | 5 | 85.07 [80.04, 89.52] | -2.13 [-6.19, 2.52], p=0.320 | 12.22 [10.01, 14.80] | 0.70 [-1.05, 2.24], p=0.380 |
| wildfire-residual | 3 | 89.77 [86.58, 92.03] | 2.56 [-0.54, 6.49], p=0.114 | 9.90 [8.56, 11.35] | -1.63 [-3.36, -0.26], p=0.020 |
