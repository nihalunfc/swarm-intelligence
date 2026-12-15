# Multi-seed results

## vmas-navigation-mappo

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | success | return | collisions |
| :-- | --: | --: | --: |
| swarm (trained) | 0.94 [0.86, 0.99] | 12.91 [11.84, 13.88] | 2.32 [1.42, 3.42] |
| no-op | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| random | 0.00 [0.00, 0.00] | -4.48 [-6.52, -2.68] | 3.52 [1.92, 5.40] |
| go to goal | 0.98 [0.94, 1.00] | -0.83 [-10.53, 7.20] | 16.04 [8.00, 25.64] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | success | return | collisions |
| :-- | --: | --: | --: |
| no-op | 0.94 [0.86, 0.99], p=<0.001 | 12.91 [11.84, 13.88], p=<0.001 | 2.32 [1.42, 3.42], p=<0.001 |
| random | 0.94 [0.86, 0.99], p=<0.001 | 17.38 [15.43, 19.52], p=<0.001 | -1.20 [-3.09, 0.52], p=0.188 |
| go to goal | -0.04 [-0.12, 0.03], p=0.326 | 13.74 [5.76, 23.37], p=<0.001 | -13.72 [-23.12, -5.95], p=<0.001 |
