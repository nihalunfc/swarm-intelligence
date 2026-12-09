# Multi-seed results

## wildfire-scale

5 training seeds (0, 1, 2, 3, 4) x 30 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 60.86 [49.93, 71.21] | 400.80 [294.85, 512.71] | 61.07 [48.45, 74.86] | 1.00 [1.00, 1.00] | -39.28 [-50.47, -28.69] |
| no drones | 21.31 [15.87, 27.06] | 805.77 [746.87, 861.50] | 117.40 [106.73, 128.30] | 1.00 [1.00, 1.00] | -79.78 [-85.35, -73.89] |
| random | 30.35 [23.73, 37.08] | 713.17 [644.30, 781.00] | 105.50 [93.93, 117.17] | 1.00 [1.00, 1.00] | -70.52 [-77.30, -63.63] |
| nearest-fire rule | 89.01 [85.65, 92.10] | 112.53 [80.93, 146.90] | 32.80 [26.97, 39.23] | 1.00 [1.00, 1.00] | -10.45 [-13.89, -7.29] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 39.55 [30.65, 48.31], p=<0.001 | -404.97 [-494.69, -313.90], p=<0.001 | -56.33 [-63.62, -49.05], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 40.50 [31.39, 49.47], p=<0.001 |
| random | 30.50 [23.42, 37.44], p=<0.001 | -312.37 [-383.40, -239.77], p=<0.001 | -44.43 [-51.70, -36.91], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 31.24 [23.98, 38.34], p=<0.001 |
| nearest-fire rule | -28.15 [-37.26, -19.80], p=<0.001 | 288.27 [202.76, 381.56], p=<0.001 | 28.27 [18.72, 38.85], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | -28.83 [-38.16, -20.28], p=<0.001 |
