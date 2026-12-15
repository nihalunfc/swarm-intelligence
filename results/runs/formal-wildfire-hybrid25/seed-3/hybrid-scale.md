# Scale test: rule-led hybrid drone swarm

Trained with 6 drones on a 16x16 forest only; every other size is a zero-shot test on a forest tiled with one launch pad per 16x16 tile. 25 test fires per size (seeds 10000+, never used in training or validation), the same fires for every policy. Mean [95% bootstrap interval over training seeds and fires]. Sensor noise is Gaussian noise on the drones' inputs; the nearest-fire rule reads the true state, so its row does not change with noise (the rule "from observations" reads the drones' noisy inputs).

Gate: each drone follows the rule unless its best override beats "follow rule" by a margin chosen on 20 validation fires with 6 drones and with 100 drones (the worst size counts) (an infinite margin is the rule itself). "gate off" is the same network acting greedily.

Chosen margins: hybrid: inf

## forest_saved_pct, sensor noise 0.0

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 90.8 [88.0, 93.3] | 89.9 [86.3, 93.0] | 91.4 [90.0, 92.8] | 87.5 [85.9, 89.0] |
| nearest-fire rule (from observations) | 91.2 [88.4, 93.7] | 88.2 [83.7, 91.7] | 90.6 [88.8, 92.2] | 86.9 [85.3, 88.6] |
| &nbsp;&nbsp;minus rule | +0.4 [-1.7, +2.6] | -1.8 [-5.8, +1.6] | -0.9 [-2.4, +0.6] | -0.6 [-0.8, -0.3] |
| hybrid | 90.8 [87.9, 93.3] | 89.9 [86.2, 93.1] | 91.4 [90.1, 92.8] | 87.5 [86.0, 89.1] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| hybrid, gate off | 91.1 [88.7, 93.2] | 77.8 [68.0, 85.8] | 69.6 [63.7, 75.3] | 71.4 [69.0, 73.9] |
| &nbsp;&nbsp;minus rule | +0.3 [-1.0, +1.6] | -12.1 [-19.6, -6.1] | -21.9 [-26.6, -17.0] | -16.1 [-17.6, -14.6] |

## forest_saved_pct, sensor noise 0.1

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 90.8 [88.1, 93.3] | 89.9 [86.3, 93.2] | 91.4 [90.0, 92.8] | 87.5 [86.0, 89.1] |
| nearest-fire rule (from observations) | 78.8 [71.0, 85.9] | 78.3 [72.0, 84.1] | 80.5 [75.7, 84.8] | 82.3 [80.4, 84.4] |
| &nbsp;&nbsp;minus rule | -12.0 [-20.9, -5.1] | -11.6 [-17.1, -6.8] | -11.0 [-14.6, -7.5] | -5.2 [-5.6, -4.7] |
| hybrid | 90.8 [88.0, 93.2] | 89.9 [86.3, 93.1] | 91.4 [90.1, 92.8] | 87.5 [85.9, 89.2] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| hybrid, gate off | 54.4 [45.9, 62.2] | 44.5 [36.3, 52.6] | 45.2 [38.1, 52.5] | 58.9 [53.7, 64.3] |
| &nbsp;&nbsp;minus rule | -36.4 [-44.4, -29.4] | -45.4 [-52.3, -38.9] | -46.2 [-52.4, -40.0] | -28.6 [-32.6, -24.5] |

## forest_saved_pct, sensor noise 0.3

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 90.8 [87.9, 93.3] | 89.9 [86.3, 93.2] | 91.4 [90.0, 92.7] | 87.5 [86.0, 89.0] |
| nearest-fire rule (from observations) | 57.1 [47.9, 66.5] | 55.1 [47.7, 61.9] | 49.5 [42.5, 56.7] | 56.7 [50.7, 62.5] |
| &nbsp;&nbsp;minus rule | -33.7 [-42.5, -25.3] | -34.9 [-41.5, -28.3] | -41.9 [-48.0, -35.4] | -30.8 [-35.3, -26.1] |
| hybrid | 90.8 [88.0, 93.3] | 89.9 [86.1, 93.0] | 91.4 [90.0, 92.8] | 87.5 [86.0, 89.1] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| hybrid, gate off | 44.1 [34.8, 53.2] | 28.1 [21.7, 35.2] | 24.3 [18.2, 30.2] | 25.3 [18.4, 32.4] |
| &nbsp;&nbsp;minus rule | -46.7 [-55.2, -38.2] | -61.8 [-66.9, -56.4] | -67.2 [-72.0, -62.0] | -62.2 [-67.4, -56.8] |

## How often drones leave the rule (% of drone-steps)

| policy | noise | 6 | 24 | 100 | 1,000 |
| :-- | --: | --: | --: | --: | --: |
| hybrid, gate off | 0.0 | 11.71 | 32.98 | 47.68 | 56.97 |
| hybrid, gate off | 0.1 | 71.04 | 68.93 | 69.20 | 67.81 |
| hybrid, gate off | 0.3 | 86.28 | 84.15 | 83.17 | 82.41 |
| hybrid | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid | 0.1 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid | 0.3 | 0.00 | 0.00 | 0.00 | 0.00 |
