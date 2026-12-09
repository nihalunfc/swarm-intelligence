# Multi-seed results

## formal-wildfire-hybrid

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 90.12 [87.95, 92.11] | 25.28 [20.20, 30.84] | 9.88 [8.56, 11.28] | 1.00 [1.00, 1.00] | -2.35 [-2.92, -1.83] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -18.69 [-20.21, -17.05] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -17.41 [-19.02, -15.79] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.37 [-3.07, -1.75] |
| nearest-fire rule (from observations) | 87.86 [84.15, 91.06] | 31.08 [22.88, 40.58] | 11.54 [9.48, 13.84] | 1.00 [1.00, 1.00] | -2.95 [-3.91, -2.12] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 56.90 [51.42, 61.99], p=<0.001 | -145.68 [-158.70, -131.62], p=<0.001 | -28.02 [-30.94, -25.00], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 16.34 [14.84, 17.73], p=<0.001 |
| random | 53.32 [47.41, 59.31], p=<0.001 | -136.50 [-151.82, -121.37], p=<0.001 | -24.82 [-27.84, -21.73], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 15.06 [13.48, 16.67], p=<0.001 |
| nearest-fire rule | 0.02 [-2.34, 2.49], p=0.990 | -0.06 [-6.37, 6.00], p=0.990 | -0.48 [-2.05, 1.06], p=0.555 | 0.00 [0.00, 0.00], p=1.000 | 0.02 [-0.60, 0.66], p=0.966 |
| nearest-fire rule (from observations) | 2.26 [-0.27, 5.14], p=0.091 | -5.80 [-13.16, 0.70], p=0.091 | -1.66 [-3.27, -0.13], p=0.032 | 0.00 [0.00, 0.00], p=1.000 | 0.61 [-0.07, 1.36], p=0.082 |
