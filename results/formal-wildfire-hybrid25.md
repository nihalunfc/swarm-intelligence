# Multi-seed results

## formal-wildfire-hybrid25

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 90.02 [87.71, 92.09] | 25.54 [20.26, 31.47] | 9.88 [8.54, 11.31] | 1.00 [1.00, 1.00] | -2.40 [-3.02, -1.86] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -18.69 [-20.21, -17.05] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -17.41 [-19.02, -15.79] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.37 [-3.07, -1.75] |
| nearest-fire rule (from observations) | 87.86 [84.15, 91.06] | 31.08 [22.88, 40.58] | 11.54 [9.48, 13.84] | 1.00 [1.00, 1.00] | -2.95 [-3.91, -2.12] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 56.80 [51.27, 61.92], p=<0.001 | -145.42 [-158.51, -131.25], p=<0.001 | -28.02 [-30.98, -24.98], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 16.29 [14.77, 17.69], p=<0.001 |
| random | 53.22 [47.45, 59.11], p=<0.001 | -136.24 [-151.31, -121.47], p=<0.001 | -24.82 [-27.89, -21.76], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 15.00 [13.46, 16.61], p=<0.001 |
| nearest-fire rule | -0.08 [-2.54, 2.52], p=0.924 | 0.20 [-6.46, 6.51], p=0.924 | -0.48 [-2.04, 1.04], p=0.544 | 0.00 [0.00, 0.00], p=1.000 | -0.03 [-0.68, 0.64], p=0.900 |
| nearest-fire rule (from observations) | 2.16 [-0.61, 5.12], p=0.129 | -5.54 [-13.11, 1.56], p=0.129 | -1.66 [-3.36, -0.09], p=0.038 | 0.00 [0.00, 0.00], p=1.000 | 0.55 [-0.18, 1.32], p=0.141 |
