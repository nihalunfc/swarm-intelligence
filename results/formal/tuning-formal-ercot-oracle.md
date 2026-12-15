# Baseline tuning on validation: formal-ercot-oracle

Config `configs/formal/ercot-oracle.yaml`. Score: spread cut % + 100 * daily peak cut / fleet MW (validation).

| rule | setting | spread cut % | daily peak cut MW | score |
| :-- | :-- | --: | --: | --: |
| threshold rule | `{"band": 0.25}` | 5.64 | 28 | 8.42 |
| threshold rule | `{"band": 0.5}` | 5.79 | 30 | 8.77 |
| threshold rule | `{"band": 1.0}` | 6.22 | 34 | 9.65 |
| threshold rule | `{"band": 2.0}` **(chosen)** | 7.15 | 46 | 11.78 |
| proportional rule | `{"gain": 0.5}` **(chosen)** | 12.41 | 203 | 32.69 |
| proportional rule | `{"gain": 0.75}` | 11.08 | 127 | 23.79 |
| proportional rule | `{"gain": 1.0}` | 10.00 | 92 | 19.23 |
| proportional rule | `{"gain": 1.5}` | 8.69 | 73 | 16.02 |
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
| MPC (24 h forecast) | `{"forecast": "naive"}` | 7.93 | 99 | 17.84 |
| MPC (24 h forecast) | `{"forecast": "ridge"}` **(chosen)** | 8.41 | 109 | 19.30 |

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
