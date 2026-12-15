# Multi-seed results

## formal-wildfire-mappo

5 training seeds (10, 11, 12, 13, 14) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 72.07 [65.19, 78.43] | 71.51 [55.22, 89.11] | 16.95 [13.79, 20.40] | 0.99 [0.96, 1.00] | -6.95 [-8.71, -5.32] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -16.90 [-18.36, -15.32] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -15.98 [-17.53, -14.43] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.33 [-3.03, -1.72] |
| nearest-fire rule (from observations) | 87.86 [84.15, 91.06] | 31.08 [22.88, 40.58] | 11.54 [9.48, 13.84] | 1.00 [1.00, 1.00] | -2.91 [-3.86, -2.09] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 38.85 [31.52, 46.04], p=<0.001 | -99.45 [-117.86, -80.68], p=<0.001 | -20.95 [-24.36, -17.55], p=<0.001 | -0.01 [-0.04, 0.00], p=0.339 | 9.95 [8.07, 11.79], p=<0.001 |
| random | 35.26 [27.71, 43.37], p=<0.001 | -90.27 [-111.03, -70.95], p=<0.001 | -17.75 [-21.32, -14.19], p=<0.001 | -0.01 [-0.04, 0.00], p=0.339 | 9.03 [7.09, 11.10], p=<0.001 |
| nearest-fire rule | -18.03 [-24.37, -11.94], p=<0.001 | 46.17 [30.56, 62.38], p=<0.001 | 6.59 [3.57, 9.62], p=<0.001 | -0.01 [-0.04, 0.00], p=0.339 | -4.62 [-6.24, -3.06], p=<0.001 |
| nearest-fire rule (from observations) | -15.79 [-21.96, -9.75], p=<0.001 | 40.43 [24.95, 56.22], p=<0.001 | 5.41 [2.46, 8.52], p=<0.001 | -0.01 [-0.04, 0.00], p=0.339 | -4.04 [-5.62, -2.50], p=<0.001 |
