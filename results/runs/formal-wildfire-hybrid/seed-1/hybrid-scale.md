# Scale test: rule-led hybrid drone swarm

Trained with 6 drones on a 16x16 forest only; every other size is a zero-shot test on a forest tiled with one launch pad per 16x16 tile. 10 test fires per size (seeds 10000+, never used in training or validation), the same fires for every policy. Mean [95% bootstrap interval over training seeds and fires]. Sensor noise is Gaussian noise on the drones' inputs; the nearest-fire rule reads the true state, so its row does not change with noise (the rule "from observations" reads the drones' noisy inputs).

Gate: each drone follows the rule unless its best override beats "follow rule" by a margin chosen on 20 validation fires with 6 drones and with 100 drones (the worst size counts) (an infinite margin is the rule itself). "gate off" is the same network acting greedily.

Chosen margins: hybrid: inf

## forest_saved_pct, sensor noise 0.0

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 92.2 [89.2, 95.1] | 88.8 [83.4, 93.8] | 90.6 [88.2, 93.0] | 86.4 [84.3, 88.8] |
| nearest-fire rule (from observations) | 92.7 [89.8, 95.4] | 84.6 [75.0, 92.3] | 89.9 [87.3, 92.2] | 85.8 [83.7, 88.1] |
| &nbsp;&nbsp;minus rule | +0.5 [-2.7, +4.3] | -4.3 [-13.3, +2.6] | -0.7 [-3.4, +1.7] | -0.7 [-1.0, -0.4] |
| hybrid | 92.2 [89.2, 95.2] | 88.8 [82.9, 93.6] | 90.6 [88.1, 92.9] | 86.4 [84.3, 88.9] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| hybrid, gate off | 92.2 [89.0, 95.2] | 88.8 [83.0, 93.6] | 90.6 [88.1, 93.1] | 86.4 [84.3, 88.8] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |

## forest_saved_pct, sensor noise 0.1

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 92.2 [89.2, 95.0] | 88.8 [83.3, 93.9] | 90.6 [88.2, 93.0] | 86.4 [84.3, 88.8] |
| nearest-fire rule (from observations) | 78.2 [65.3, 87.8] | 77.1 [66.4, 88.0] | 79.8 [72.9, 86.5] | 80.9 [78.4, 83.6] |
| &nbsp;&nbsp;minus rule | -14.0 [-27.0, -3.8] | -11.7 [-23.7, -1.6] | -10.9 [-16.3, -5.8] | -5.6 [-6.2, -5.0] |
| hybrid | 92.2 [88.9, 95.1] | 88.8 [83.1, 93.8] | 90.6 [88.2, 93.0] | 86.4 [84.3, 88.8] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| hybrid, gate off | 92.2 [89.2, 95.2] | 88.8 [83.1, 93.6] | 90.6 [88.2, 93.1] | 86.4 [84.3, 88.7] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |

## forest_saved_pct, sensor noise 0.3

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 92.2 [89.2, 95.2] | 88.8 [83.0, 93.8] | 90.6 [88.1, 93.0] | 86.4 [84.3, 88.7] |
| nearest-fire rule (from observations) | 59.0 [46.5, 72.5] | 56.4 [42.7, 69.5] | 49.2 [37.4, 61.4] | 52.5 [44.5, 61.2] |
| &nbsp;&nbsp;minus rule | -33.2 [-43.9, -21.9] | -32.4 [-46.1, -21.1] | -41.5 [-52.1, -30.1] | -33.9 [-40.0, -27.5] |
| hybrid | 92.2 [89.1, 95.0] | 88.8 [83.1, 93.8] | 90.6 [88.2, 92.9] | 86.4 [84.5, 88.9] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| hybrid, gate off | 92.2 [89.1, 95.2] | 88.8 [82.9, 93.9] | 90.6 [88.2, 93.0] | 86.4 [84.3, 88.8] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |

## How often drones leave the rule (% of drone-steps)

| policy | noise | 6 | 24 | 100 | 1,000 |
| :-- | --: | --: | --: | --: | --: |
| hybrid, gate off | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid, gate off | 0.1 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid, gate off | 0.3 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid | 0.1 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid | 0.3 | 0.00 | 0.00 | 0.00 | 0.00 |
