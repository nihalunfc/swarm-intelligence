# Multi-seed results

## vmas-navigation

5 training seeds (0, 1, 2, 3, 4) x 50 test episode(s). Mean with 95% bootstrap interval (seeds and episodes resampled; rules have no training seed, so their interval covers episodes only).

| policy | success | return | collisions |
| :-- | --: | --: | --: |
| swarm (trained) | 0.93 [0.87, 0.98] | 15.27 [14.30, 16.23] | 0.08 [0.00, 0.22] |
| no-op | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| random | 0.00 [0.00, 0.00] | -4.48 [-6.52, -2.68] | 3.52 [1.92, 5.40] |
| go to goal | 0.98 [0.94, 1.00] | -0.83 [-10.53, 7.20] | 16.04 [8.00, 25.64] |

**Swarm minus rule** on the same episodes (difference [95% CI], bootstrap p-value over seeds and episodes):

| vs rule | success | return | collisions |
| :-- | --: | --: | --: |
| no-op | 0.93 [0.87, 0.98], p=<0.001 | 15.27 [14.30, 16.23], p=<0.001 | 0.08 [0.00, 0.22], p=0.159 |
| random | 0.93 [0.87, 0.98], p=<0.001 | 19.75 [17.54, 22.12], p=<0.001 | -3.44 [-5.30, -1.82], p=<0.001 |
| go to goal | -0.05 [-0.12, 0.02], p=0.184 | 16.10 [8.00, 25.92], p=<0.001 | -15.96 [-25.60, -8.06], p=<0.001 |
