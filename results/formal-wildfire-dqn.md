# Multi-seed results

## formal-wildfire-dqn

5 training seeds (10, 11, 12, 13, 14) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 76.31 [69.83, 81.94] | 60.66 [46.24, 77.24] | 14.97 [12.27, 18.15] | 1.00 [1.00, 1.00] | -5.87 [-7.52, -4.42] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -16.90 [-18.36, -15.32] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -15.98 [-17.53, -14.43] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.33 [-3.03, -1.72] |
| nearest-fire rule (from observations) | 87.86 [84.15, 91.06] | 31.08 [22.88, 40.58] | 11.54 [9.48, 13.84] | 1.00 [1.00, 1.00] | -2.91 [-3.86, -2.09] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 43.09 [37.45, 48.71], p=<0.001 | -110.30 [-124.70, -95.86], p=<0.001 | -22.93 [-25.77, -19.92], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 11.03 [9.59, 12.47], p=<0.001 |
| random | 39.50 [32.51, 46.74], p=<0.001 | -101.12 [-119.66, -83.22], p=<0.001 | -19.73 [-22.74, -16.55], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 10.11 [8.32, 11.97], p=<0.001 |
| nearest-fire rule | -13.80 [-19.51, -8.75], p=<0.001 | 35.32 [22.41, 49.95], p=<0.001 | 4.61 [2.32, 7.33], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | -3.53 [-4.99, -2.24], p=<0.001 |
| nearest-fire rule (from observations) | -11.55 [-16.79, -6.60], p=<0.001 | 29.58 [16.90, 42.98], p=<0.001 | 3.43 [1.29, 5.84], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | -2.96 [-4.30, -1.69], p=<0.001 |
