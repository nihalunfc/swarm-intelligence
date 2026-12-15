# Baseline tuning on validation: formal-2020

Config `configs/formal/energy-2020-forecast.yaml`. Score: spread cut % + 100 * daily peak cut / fleet MW (validation).

| rule | setting | spread cut % | daily peak cut MW | score |
| :-- | :-- | --: | --: | --: |
| threshold rule | `{"band": 0.25}` | 4.48 | -17 | 2.81 |
| threshold rule | `{"band": 0.5}` | 4.53 | -17 | 2.87 |
| threshold rule | `{"band": 1.0}` | 4.83 | 14 | 6.19 |
| threshold rule | `{"band": 2.0}` **(chosen)** | 5.25 | 56 | 10.83 |
| proportional rule | `{"gain": 0.5}` **(chosen)** | 7.81 | 234 | 31.23 |
| proportional rule | `{"gain": 0.75}` | 6.96 | 175 | 24.47 |
| proportional rule | `{"gain": 1.0}` | 6.51 | 143 | 20.80 |
| proportional rule | `{"gain": 1.5}` | 5.92 | 101 | 16.02 |
| time-of-day rule | `{"start": 14, "length": 3}` | 8.21 | 288 | 37.04 |
| time-of-day rule | `{"start": 14, "length": 4}` **(chosen)** | 11.04 | 534 | 64.46 |
| time-of-day rule | `{"start": 14, "length": 5}` | 10.83 | 497 | 60.55 |
| time-of-day rule | `{"start": 15, "length": 3}` | 8.04 | 236 | 31.67 |
| time-of-day rule | `{"start": 15, "length": 4}` | 10.43 | 245 | 34.93 |
| time-of-day rule | `{"start": 15, "length": 5}` | 10.12 | 241 | 34.19 |
| time-of-day rule | `{"start": 16, "length": 3}` | 7.34 | 45 | 11.86 |
| time-of-day rule | `{"start": 16, "length": 4}` | 9.45 | 45 | 13.98 |
| time-of-day rule | `{"start": 16, "length": 5}` | 9.17 | 49 | 14.05 |
| time-of-day rule | `{"start": 17, "length": 3}` | 6.41 | -8 | 5.64 |
| time-of-day rule | `{"start": 17, "length": 4}` | 8.31 | -4 | 7.89 |
| time-of-day rule | `{"start": 17, "length": 5}` | 7.96 | -4 | 7.53 |
| time-of-day rule | `{"start": 18, "length": 3}` | 5.53 | -4 | 5.11 |
| time-of-day rule | `{"start": 18, "length": 4}` | 7.04 | -4 | 6.61 |
| time-of-day rule | `{"start": 18, "length": 5}` | 6.55 | -4 | 6.12 |
| time-of-day rule | `{"start": 19, "length": 3}` | 4.69 | -4 | 4.27 |
| time-of-day rule | `{"start": 19, "length": 4}` | 5.71 | -4 | 5.28 |
| time-of-day rule | `{"start": 19, "length": 5}` | 5.07 | -4 | 4.64 |
| MPC (24 h forecast) | `{"forecast": "naive"}` **(chosen)** | 6.15 | 137 | 19.90 |
| MPC (24 h forecast) | `{"forecast": "ridge"}` | 6.53 | 106 | 17.14 |

Best baseline on validation: **time-of-day rule**.

`env.rule_params` for the config:

```yaml
rule_params:
  threshold:
    band: 2.0
  proportional:
    gain: 0.5
  time_of_day:
    start: 14
    length: 4
  mpc:
    forecast: naive
```
