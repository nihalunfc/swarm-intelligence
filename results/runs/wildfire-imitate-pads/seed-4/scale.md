**forest_saved_pct** by swarm size (model trained with 6 agents)

| policy | 6 agents | 24 agents | 100 agents | 1000 agents |
| :-- | --: | --: | --: | --: |
| swarm (trained) | 88.0 | 81.0 | 60.1 | 35.6 |
| no drones | 47.8 | 33.4 | 9.3 | 6.6 |
| random | 41.9 | 30.2 | 17.1 | 15.5 |
| nearest-fire rule | 91.6 | 87.8 | 91.6 | 85.9 |
| nearest-fire rule (from observations) | 92.3 | 83.2 | 87.9 | 84.9 |

**Compute** (one CPU core)

| agents | network params | choose all actions (ms) | env step (ms) | update, batch 32 (ms) | replay per transition (KB) |
| --: | --: | --: | --: | --: | --: |
| 6 | 109,574 | 0.11 | 0.9 | 2.4 | 7.6 |
| 24 | 109,574 | 0.13 | 1.1 | 6.8 | 30.2 |
| 100 | 109,574 | 0.24 | 2.6 | 27.6 | 125.8 |
| 1,000 | 109,574 | 1.29 | 48.6 | 298.3 | 1,257.8 |
