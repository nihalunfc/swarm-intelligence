# Multi-seed results

## wildfire-targets

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 88.19 [84.59, 91.31] | 30.22 [22.25, 39.45] | 11.14 [9.20, 13.33] | 1.00 [1.00, 1.00] | -2.82 [-3.74, -2.03] |
| no drones | 33.58 [27.60, 39.65] | 170.04 [154.50, 185.34] | 38.42 [34.40, 42.92] | 1.00 [1.00, 1.00] | -16.80 [-18.33, -15.25] |
| nearest-fire rule | 88.85 [85.65, 91.57] | 28.54 [21.58, 36.74] | 10.12 [8.72, 11.58] | 1.00 [1.00, 1.00] | -2.65 [-3.47, -1.96] |
| spread rule | 91.22 [88.86, 93.23] | 22.48 [17.34, 28.52] | 9.50 [8.22, 10.88] | 1.00 [1.00, 1.00] | -2.05 [-2.65, -1.53] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 54.62 [48.78, 60.19], p=<0.001 | -139.82 [-154.08, -124.88], p=<0.001 | -27.28 [-31.27, -23.67], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | 13.98 [12.49, 15.41], p=<0.001 |
| nearest-fire rule | -0.66 [-3.09, 1.85], p=0.599 | 1.68 [-4.75, 7.91], p=0.599 | 1.02 [-0.13, 2.37], p=0.087 | 0.00 [0.00, 0.00], p=1.000 | -0.17 [-0.79, 0.47], p=0.599 |
| spread rule | -3.02 [-5.35, -1.22], p=0.001 | 7.74 [3.13, 13.69], p=0.001 | 1.64 [0.65, 2.86], p=<0.001 | 0.00 [0.00, 0.00], p=1.000 | -0.77 [-1.37, -0.31], p=0.001 |
