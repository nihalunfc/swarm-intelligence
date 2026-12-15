# Multi-seed results

## wildfire-imitate-messages

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 82.61 [78.26, 86.55] | 44.53 [34.44, 55.66] | 13.27 [11.01, 15.76] | 1.00 [1.00, 1.00] | -4.25 [-5.37, -3.24] |
| no drones | 33.22 [27.52, 39.37] | 170.96 [155.22, 185.56] | 37.90 [34.48, 41.36] | 1.00 [1.00, 1.00] | -16.90 [-18.36, -15.32] |
| random | 36.80 [30.75, 42.84] | 161.78 [146.32, 177.28] | 34.70 [31.42, 38.02] | 1.00 [1.00, 1.00] | -15.98 [-17.53, -14.43] |
| nearest-fire rule | 90.10 [87.39, 92.52] | 25.34 [19.16, 32.28] | 10.36 [8.84, 12.00] | 1.00 [1.00, 1.00] | -2.33 [-3.03, -1.72] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 49.39 [43.74, 54.72], p=<0.001 | -126.43 [-140.08, -111.97], p=<0.001 | -24.63 [-27.46, -21.88], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 12.64 [11.20, 14.01], p=<0.001 |
| random | 45.80 [39.66, 52.29], p=<0.001 | -117.25 [-133.86, -101.53], p=<0.001 | -21.43 [-24.47, -18.58], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 11.73 [10.15, 13.39], p=<0.001 |
| nearest-fire rule | -7.50 [-11.33, -4.02], p=<0.001 | 19.19 [10.29, 29.00], p=<0.001 | 2.91 [0.92, 5.02], p=0.004 | 0.00 [0.00, 0.00], p=1.000 | -1.92 [-2.90, -1.03], p=<0.001 |
