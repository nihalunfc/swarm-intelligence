# Baseline tuning on validation: formal-ercot

Config `configs/formal/ercot.yaml`. Score: spread cut % + 100 * daily peak cut / fleet MW (validation).

| rule | setting | spread cut % | daily peak cut MW | score |
| :-- | :-- | --: | --: | --: |
| threshold rule | `{"band": 0.25}` | 5.41 | 10 | 6.44 |
| threshold rule | `{"band": 0.5}` | 5.56 | 12 | 6.72 |
| threshold rule | `{"band": 1.0}` | 5.92 | 16 | 7.56 |
| threshold rule | `{"band": 2.0}` **(chosen)** | 6.68 | 28 | 9.50 |
| proportional rule | `{"gain": 0.5}` **(chosen)** | 10.43 | 117 | 22.11 |
| proportional rule | `{"gain": 0.75}` | 9.52 | 91 | 18.64 |
| proportional rule | `{"gain": 1.0}` | 8.77 | 76 | 16.32 |
| proportional rule | `{"gain": 1.5}` | 7.80 | 54 | 13.21 |
| time-of-day rule | `{"start": 14, "length": 3}` | 8.55 | 123 | 20.83 |
| time-of-day rule | `{"start": 14, "length": 4}` | 11.51 | 341 | 45.58 |
| time-of-day rule | `{"start": 14, "length": 5}` **(chosen)** | 11.98 | 370 | 48.98 |
| time-of-day rule | `{"start": 15, "length": 3}` | 8.67 | 197 | 28.40 |
| time-of-day rule | `{"start": 15, "length": 4}` | 11.48 | 234 | 34.87 |
| time-of-day rule | `{"start": 15, "length": 5}` | 11.70 | 240 | 35.73 |
| time-of-day rule | `{"start": 16, "length": 3}` | 8.53 | 76 | 16.12 |
| time-of-day rule | `{"start": 16, "length": 4}` | 11.03 | 87 | 19.71 |
| time-of-day rule | `{"start": 16, "length": 5}` | 11.10 | 97 | 20.83 |
| time-of-day rule | `{"start": 17, "length": 3}` | 8.07 | 18 | 9.92 |
| time-of-day rule | `{"start": 17, "length": 4}` | 10.25 | 26 | 12.85 |
| time-of-day rule | `{"start": 17, "length": 5}` | 10.07 | 32 | 13.26 |
| time-of-day rule | `{"start": 18, "length": 3}` | 7.33 | 11 | 8.40 |
| time-of-day rule | `{"start": 18, "length": 4}` | 8.98 | 13 | 10.27 |
| time-of-day rule | `{"start": 18, "length": 5}` | 8.42 | 15 | 9.96 |
| time-of-day rule | `{"start": 19, "length": 3}` | 6.23 | -1 | 6.09 |
| time-of-day rule | `{"start": 19, "length": 4}` | 7.09 | -1 | 6.99 |
| time-of-day rule | `{"start": 19, "length": 5}` | 6.26 | 0 | 6.28 |
| MPC (24 h forecast) | `{"forecast": "naive"}` | 7.68 | 87 | 16.42 |
| MPC (24 h forecast) | `{"forecast": "ridge"}` **(chosen)** | 8.52 | 116 | 20.11 |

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
    length: 5
  mpc:
    forecast: ridge
```
