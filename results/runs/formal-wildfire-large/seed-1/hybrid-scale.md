# Scale test: rule-led hybrid drone swarm

Trained with 24 drones on a 48x48 forest only; every other size is a zero-shot test on a forest tiled with one launch pad per 16x16 tile. 10 test fires per size (seeds 10000+, never used in training or validation), the same fires for every policy. Mean [95% bootstrap interval over training seeds and fires]. Sensor noise is Gaussian noise on the drones' inputs; the nearest-fire rule reads the true state, so its row does not change with noise (the rule "from observations" reads the drones' noisy inputs).

Gate: each drone follows the rule unless its best override beats "follow rule" by a margin chosen on 20 validation fires with 24 drones and with 100, 1000 drones (the worst size counts) (an infinite margin is the rule itself). "gate off" is the same network acting greedily.

Chosen margins: large-forest hybrid: inf

## forest_saved_pct, sensor noise 0.0

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 93.3 [83.1, 98.8] | 97.8 [96.5, 98.8] | 96.5 [95.1, 97.7] | 92.9 [90.4, 95.4] |
| nearest-fire rule (from observations) | 97.8 [95.9, 99.1] | 98.3 [97.9, 98.6] | 95.9 [94.3, 97.3] | 92.3 [89.7, 95.0] |
| &nbsp;&nbsp;minus rule | +4.6 [-1.7, +15.0] | +0.5 [-0.6, +1.8] | -0.6 [-1.1, -0.2] | -0.6 [-1.0, -0.3] |
| large-forest hybrid | 93.3 [83.1, 98.9] | 97.8 [96.5, 98.9] | 96.5 [95.2, 97.7] | 92.9 [90.4, 95.4] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| large-forest hybrid, gate off | 93.6 [87.8, 98.5] | 95.5 [91.4, 98.6] | 95.3 [92.8, 97.2] | 91.4 [88.2, 94.5] |
| &nbsp;&nbsp;minus rule | +0.4 [-4.8, +6.8] | -2.3 [-5.0, -0.4] | -1.2 [-2.5, -0.3] | -1.6 [-2.3, -0.9] |

## forest_saved_pct, sensor noise 0.1

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 93.3 [83.2, 98.9] | 97.8 [96.5, 98.9] | 96.5 [95.1, 97.6] | 92.9 [90.4, 95.4] |
| nearest-fire rule (from observations) | 79.5 [64.7, 92.5] | 83.0 [69.8, 93.7] | 84.4 [73.1, 94.0] | 84.0 [78.7, 88.9] |
| &nbsp;&nbsp;minus rule | -13.8 [-25.6, -4.4] | -14.8 [-28.5, -4.6] | -12.1 [-21.9, -4.1] | -8.9 [-11.6, -6.3] |
| large-forest hybrid | 93.3 [83.0, 98.9] | 97.8 [96.5, 98.9] | 96.5 [95.2, 97.7] | 92.9 [90.4, 95.4] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| large-forest hybrid, gate off | 69.5 [58.9, 80.2] | 80.7 [69.6, 90.6] | 78.8 [69.4, 86.7] | 81.4 [77.3, 85.4] |
| &nbsp;&nbsp;minus rule | -23.7 [-35.8, -12.1] | -17.2 [-27.1, -7.2] | -17.7 [-26.4, -10.4] | -11.5 [-13.3, -9.8] |

## forest_saved_pct, sensor noise 0.3

| policy | 6 drones | 24 drones | 100 drones | 1,000 drones |
| :-- | --: | --: | --: | --: |
| nearest-fire rule | 93.3 [83.4, 98.9] | 97.8 [96.4, 98.8] | 96.5 [95.2, 97.7] | 92.9 [90.4, 95.4] |
| nearest-fire rule (from observations) | 61.8 [43.0, 79.9] | 56.5 [43.7, 68.2] | 43.8 [34.1, 53.0] | 38.0 [29.5, 46.4] |
| &nbsp;&nbsp;minus rule | -31.5 [-46.2, -18.2] | -41.4 [-52.9, -29.7] | -52.6 [-60.9, -44.4] | -54.9 [-61.0, -48.9] |
| large-forest hybrid | 93.3 [83.1, 98.9] | 97.8 [96.6, 98.9] | 96.5 [95.1, 97.7] | 92.9 [90.3, 95.5] |
| &nbsp;&nbsp;minus rule | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| large-forest hybrid, gate off | 59.0 [47.6, 70.3] | 44.2 [37.1, 50.2] | 40.2 [29.1, 50.5] | 53.3 [45.0, 62.1] |
| &nbsp;&nbsp;minus rule | -34.2 [-45.6, -22.6] | -53.6 [-59.1, -48.4] | -56.3 [-66.0, -47.0] | -39.6 [-46.1, -32.9] |

## How often drones leave the rule (% of drone-steps)

| policy | noise | 6 | 24 | 100 | 1,000 |
| :-- | --: | --: | --: | --: | --: |
| large-forest hybrid, gate off | 0.0 | 7.27 | 11.17 | 6.43 | 8.53 |
| large-forest hybrid, gate off | 0.1 | 30.76 | 38.01 | 37.02 | 32.84 |
| large-forest hybrid, gate off | 0.3 | 52.84 | 51.95 | 48.75 | 47.76 |
| large-forest hybrid | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 |
| large-forest hybrid | 0.1 | 0.00 | 0.00 | 0.00 | 0.00 |
| large-forest hybrid | 0.3 | 0.00 | 0.00 | 0.00 | 0.00 |
