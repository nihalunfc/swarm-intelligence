# Baseline tuning on validation: formal-ontario

Config `configs/formal/ontario.yaml`. Score: spread cut % + 100 * daily peak cut / fleet MW (validation).

| rule | setting | spread cut % | daily peak cut MW | score |
| :-- | :-- | --: | --: | --: |
| threshold rule | `{"band": 0.25}` | 8.80 | 42 | 12.27 |
| threshold rule | `{"band": 0.5}` | 9.04 | 46 | 12.83 |
| threshold rule | `{"band": 1.0}` | 9.47 | 55 | 13.99 |
| threshold rule | `{"band": 2.0}` **(chosen)** | 10.30 | 65 | 15.67 |
| proportional rule | `{"gain": 0.5}` **(chosen)** | 15.60 | 237 | 35.03 |
| proportional rule | `{"gain": 0.75}` | 14.62 | 179 | 29.31 |
| proportional rule | `{"gain": 1.0}` | 13.58 | 156 | 26.41 |
| proportional rule | `{"gain": 1.5}` | 12.32 | 124 | 22.51 |
| time-of-day rule | `{"start": 14, "length": 3}` | 11.61 | 30 | 14.11 |
| time-of-day rule | `{"start": 14, "length": 4}` | 15.74 | 172 | 29.90 |
| time-of-day rule | `{"start": 14, "length": 5}` | 17.15 | 376 | 48.07 |
| time-of-day rule | `{"start": 15, "length": 3}` | 13.66 | 166 | 27.34 |
| time-of-day rule | `{"start": 15, "length": 4}` | 17.94 | 376 | 48.80 |
| time-of-day rule | `{"start": 15, "length": 5}` | 18.87 | 572 | 65.91 |
| time-of-day rule | `{"start": 16, "length": 3}` | 15.21 | 330 | 42.33 |
| time-of-day rule | `{"start": 16, "length": 4}` | 19.33 | 518 | 61.92 |
| time-of-day rule | `{"start": 16, "length": 5}` **(chosen)** | 19.60 | 594 | 68.41 |
| time-of-day rule | `{"start": 17, "length": 3}` | 15.56 | 289 | 39.28 |
| time-of-day rule | `{"start": 17, "length": 4}` | 19.03 | 356 | 48.27 |
| time-of-day rule | `{"start": 17, "length": 5}` | 18.49 | 349 | 47.19 |
| time-of-day rule | `{"start": 18, "length": 3}` | 14.59 | 120 | 24.45 |
| time-of-day rule | `{"start": 18, "length": 4}` | 16.79 | 121 | 26.72 |
| time-of-day rule | `{"start": 18, "length": 5}` | 15.55 | 120 | 25.39 |
| time-of-day rule | `{"start": 19, "length": 3}` | 12.20 | 34 | 14.97 |
| time-of-day rule | `{"start": 19, "length": 4}` | 12.91 | 34 | 15.68 |
| time-of-day rule | `{"start": 19, "length": 5}` | 11.43 | 34 | 14.21 |
| MPC (24 h forecast) | `{"forecast": "naive"}` | 11.94 | 140 | 23.41 |
| MPC (24 h forecast) | `{"forecast": "ridge"}` **(chosen)** | 13.52 | 151 | 25.94 |

Best baseline on validation: **time-of-day rule**.

`env.rule_params` for the config:

```yaml
rule_params:
  threshold:
    band: 2.0
  proportional:
    gain: 0.5
  time_of_day:
    start: 16
    length: 5
  mpc:
    forecast: ridge
```
