# Multi-seed results

## wildfire-imitate-pads

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 85.07 [80.04, 89.52] | 38.22 [26.84, 51.08] | 12.22 [10.01, 14.80] | 1.00 [0.98, 1.00] | -3.62 [-4.91, -2.48] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -16.90 [-18.36, -15.32] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -15.98 [-17.53, -14.43] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.33 [-3.03, -1.72] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 51.85 [45.40, 58.00], p=<0.001 | -132.74 [-148.48, -116.23], p=<0.001 | -25.68 [-28.62, -22.70], p=<0.001 | -0.00 [-0.02, 0.00], p=1.000 | 13.27 [11.62, 14.85], p=<0.001 |
| random | 48.27 [41.35, 55.15], p=<0.001 | -123.56 [-141.19, -105.85], p=<0.001 | -22.48 [-25.67, -19.30], p=<0.001 | -0.00 [-0.02, 0.00], p=1.000 | 12.36 [10.58, 14.12], p=<0.001 |
| nearest-fire rule | -5.03 [-9.76, -0.60], p=0.025 | 12.88 [1.54, 24.98], p=0.025 | 1.86 [-0.32, 4.18], p=0.095 | -0.00 [-0.02, 0.00], p=1.000 | -1.29 [-2.50, -0.15], p=0.025 |
