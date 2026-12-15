**forest_saved_pct** by swarm size (model trained with 24 agents)

| policy | 6 agents | 24 agents | 100 agents | 1000 agents |
| :-- | --: | --: | --: | --: |
| swarm (trained) | 58.0 | 58.3 | 51.1 | 46.3 |
| no drones | 47.8 | 33.4 | 9.3 | 6.6 |
| random | 41.9 | 30.2 | 17.1 | 15.5 |
| nearest-fire rule | 91.6 | 87.8 | 91.6 | 85.9 |
| nearest-fire rule (from observations) | 92.3 | 83.2 | 87.9 | 84.9 |

**Compute** (one CPU core)

| agents | network params | choose all actions (ms) | env step (ms) | update, batch 32 (ms) | replay per transition (KB) |
| --: | --: | --: | --: | --: | --: |
| 6 | 109,574 | 0.18 | 1.3 | 3.0 | 7.6 |
| 24 | 109,574 | 0.21 | 1.7 | 8.5 | 30.2 |
| 100 | 109,574 | 0.32 | 3.7 | 34.8 | 125.8 |
| 1,000 | 109,574 | 1.65 | 68.9 | 320.0 | 1,257.8 |
