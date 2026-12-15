# Multi-seed results

## formal-wildfire-residual

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 89.36 [86.15, 91.81] | 27.24 [20.98, 35.46] | 10.24 [8.70, 12.06] | 1.00 [1.00, 1.00] | -2.59 [-3.47, -1.94] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -18.69 [-20.21, -17.05] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -17.41 [-19.02, -15.79] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.37 [-3.07, -1.75] |
| nearest-fire rule (from observations) | 87.86 [84.15, 91.06] | 31.08 [22.88, 40.58] | 11.54 [9.48, 13.84] | 1.00 [1.00, 1.00] | -2.95 [-3.91, -2.12] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 56.14 [50.49, 61.60], p=<0.001 | -143.72 [-157.70, -129.25], p=<0.001 | -27.66 [-30.60, -24.67], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 16.10 [14.56, 17.60], p=<0.001 |
| random | 52.56 [46.62, 58.63], p=<0.001 | -134.54 [-150.09, -119.34], p=<0.001 | -24.46 [-27.50, -21.35], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 14.81 [13.21, 16.45], p=<0.001 |
| nearest-fire rule | -0.74 [-3.99, 2.20], p=0.641 | 1.90 [-5.62, 10.22], p=0.641 | -0.12 [-1.83, 1.75], p=0.889 | 0.00 [0.00, 0.00], p=1.000 | -0.22 [-1.10, 0.56], p=0.596 |
| nearest-fire rule (from observations) | 1.50 [-1.48, 4.43], p=0.294 | -3.84 [-11.34, 3.78], p=0.294 | -1.30 [-2.88, 0.26], p=0.106 | 0.00 [0.00, 0.00], p=1.000 | 0.36 [-0.44, 1.13], p=0.346 |
