# Multi-seed results

## formal-wildfire-large

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| swarm (trained) | 97.46 [96.71, 98.05] | 58.59 [44.88, 75.86] | 19.27 [16.78, 21.96] | 1.00 [1.00, 1.00] | -5.32 [-7.15, -3.90] |
| no drones | 28.45 [23.88, 33.13] | 1,648.40 [1,540.57, 1,753.87] | 174.28 [159.84, 188.22] | 0.38 [0.24, 0.52] | -178.20 [-188.85, -167.38] |
| random | 29.95 [26.21, 33.84] | 1,613.84 [1,524.39, 1,700.18] | 167.38 [153.82, 180.68] | 0.14 [0.06, 0.24] | -172.09 [-180.75, -163.12] |
| nearest-fire rule | 97.43 [96.74, 98.00] | 59.18 [46.06, 75.04] | 19.28 [16.90, 21.92] | 1.00 [1.00, 1.00] | -5.45 [-7.07, -4.11] |
| nearest-fire rule (from observations) | 97.87 [97.44, 98.24] | 49.08 [40.64, 59.06] | 17.96 [16.02, 20.02] | 1.00 [1.00, 1.00] | -4.43 [-5.46, -3.57] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | forest_saved_pct | burned_cells | peak_fire_cells | contained | return |
| :-- | --: | --: | --: | --: | --: |
| no drones | 69.00 [64.61, 73.40], p=<0.001 | -1,589.81 [-1,691.14, -1,488.71], p=<0.001 | -155.01 [-168.41, -141.54], p=<0.001 | 0.62 [0.48, 0.76], p=<0.001 | 172.88 [162.66, 183.06], p=<0.001 |
| random | 67.50 [63.80, 71.11], p=<0.001 | -1,555.25 [-1,638.33, -1,469.94], p=<0.001 | -148.11 [-160.63, -135.51], p=<0.001 | 0.86 [0.76, 0.94], p=<0.001 | 166.77 [158.20, 175.05], p=<0.001 |
| nearest-fire rule | 0.03 [-0.83, 0.80], p=0.926 | -0.59 [-18.41, 19.21], p=0.927 | -0.01 [-2.67, 2.75], p=0.981 | 0.00 [0.00, 0.00], p=1.000 | 0.13 [-1.93, 1.95], p=0.866 |
| nearest-fire rule (from observations) | -0.41 [-1.22, 0.26], p=0.267 | 9.51 [-6.02, 28.17], p=0.267 | 1.31 [-1.42, 4.35], p=0.378 | 0.00 [0.00, 0.00], p=1.000 | -0.89 [-2.84, 0.71], p=0.322 |
