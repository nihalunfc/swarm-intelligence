# Multi-seed results

## wildfire-mappo

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 72.86 [65.15, 80.04] | 69.48 [51.09, 89.22] | 16.39 [13.33, 19.46] | 0.99 [0.97, 1.00] | -6.75 [-8.72, -4.91] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -16.90 [-18.36, -15.32] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -15.98 [-17.53, -14.43] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.33 [-3.03, -1.72] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 39.64 [31.45, 47.32], p=<0.001 | -101.48 [-121.13, -80.51], p=<0.001 | -21.51 [-24.73, -18.12], p=<0.001 | -0.01 [-0.03, 0.00], p=0.639 | 10.15 [8.05, 12.11], p=<0.001 |
| random | 36.06 [28.30, 44.16], p=<0.001 | -92.30 [-113.04, -72.46], p=<0.001 | -18.31 [-21.59, -15.08], p=<0.001 | -0.01 [-0.03, 0.00], p=0.639 | 9.23 [7.25, 11.30], p=<0.001 |
| nearest-fire rule | -17.24 [-24.47, -10.37], p=<0.001 | 44.14 [26.56, 62.63], p=<0.001 | 6.03 [3.34, 8.76], p=<0.001 | -0.01 [-0.03, 0.00], p=0.639 | -4.41 [-6.26, -2.66], p=<0.001 |
