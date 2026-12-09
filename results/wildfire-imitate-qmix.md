# Multi-seed results

## wildfire-imitate-qmix

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 86.28 [82.74, 89.42] | 35.14 [27.09, 44.18] | 11.55 [9.81, 13.46] | 1.00 [1.00, 1.00] | -3.31 [-4.22, -2.51] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -16.90 [-18.36, -15.32] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -15.98 [-17.53, -14.43] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.33 [-3.03, -1.72] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 53.06 [47.30, 58.50], p=<0.001 | -135.82 [-149.75, -121.08], p=<0.001 | -26.35 [-29.14, -23.51], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 13.58 [12.11, 14.97], p=<0.001 |
| random | 49.47 [43.56, 55.76], p=<0.001 | -126.64 [-142.75, -111.52], p=<0.001 | -23.15 [-26.08, -20.25], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 12.66 [11.15, 14.27], p=<0.001 |
| nearest-fire rule | -3.83 [-6.97, -0.84], p=0.014 | 9.80 [2.15, 17.84], p=0.014 | 1.19 [-0.53, 2.88], p=0.165 | 0.00 [0.00, 0.00], p=1.000 | -0.98 [-1.78, -0.22], p=0.014 |
