# Multi-seed results

## wildfire

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 78.05 [71.54, 83.74] | 56.18 [41.63, 72.85] | 14.78 [12.14, 17.82] | 1.00 [0.98, 1.00] | -5.42 [-7.08, -3.96] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -16.90 [-18.36, -15.32] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -15.98 [-17.53, -14.43] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.33 [-3.03, -1.72] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 44.84 [38.36, 51.06], p=<0.001 | -114.78 [-130.70, -98.21], p=<0.001 | -23.12 [-25.93, -20.14], p=<0.001 | -0.00 [-0.02, 0.00], p=1.000 | 11.48 [9.82, 13.07], p=<0.001 |
| random | 41.25 [34.13, 48.22], p=<0.001 | -105.60 [-123.45, -87.38], p=<0.001 | -19.92 [-23.02, -16.84], p=<0.001 | -0.00 [-0.02, 0.00], p=1.000 | 10.56 [8.74, 12.34], p=<0.001 |
| nearest-fire rule | -12.05 [-18.39, -6.72], p=<0.001 | 30.84 [17.20, 47.07], p=<0.001 | 4.42 [1.97, 7.26], p=<0.001 | -0.00 [-0.02, 0.00], p=1.000 | -3.08 [-4.71, -1.72], p=<0.001 |
