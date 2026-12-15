# Compute used by the formal study

GitHub Actions runs 48234813826, 48236478023, 48236555235, 48284720305, 49614842346; GitHub-hosted ubuntu-latest runners (4 vCPU, no GPU). Job-minutes are runner wall time including installation; training minutes are from each seed's manifest.json.

| experiment | jobs | job-minutes | training minutes per seed |
| :-- | --: | --: | --: |
| build | 1 | 8 | – |
| citylearn | 2 | 144 | 69.9 |
| collect | 4 | 2 | – |
| formal-2020 | 5 | 8 | 0.9 |
| formal-2020-agent-id | 5 | 10 | 1.2 |
| formal-2020-independent | 5 | 9 | 1.1 |
| formal-2020-large-net | 5 | 17 | 2.6 |
| formal-2020-no-calendar | 5 | 8 | 0.9 |
| formal-2020-no-swarm-soc | 5 | 8 | 1.0 |
| formal-2020-no-weather | 5 | 9 | 1.0 |
| formal-2020-openmeteo | 10 | 17 | 1.0 |
| formal-2020-own-reward | 5 | 9 | 1.0 |
| formal-2020-small-net | 5 | 6 | 0.4 |
| formal-ercot | 10 | 55 | 4.7 |
| formal-ercot-oracle | 5 | 30 | 5.2 |
| formal-ercot-peak10 | 5 | 26 | 4.5 |
| formal-ercot-peak50 | 5 | 28 | 4.7 |
| formal-ontario | 10 | 63 | 5.6 |
| formal-ontario-peak10 | 5 | 27 | 4.7 |
| formal-ontario-peak50 | 5 | 26 | 4.4 |
| formal-wildfire-dqn | 5 | 111 | 21.3 |
| formal-wildfire-hybrid | 5 | 179 | 26.7 |
| formal-wildfire-hybrid25 | 5 | 310 | 29.4 |
| formal-wildfire-large | 5 | 730 | 91.4 |
| formal-wildfire-mappo | 5 | 55 | 10.2 |
| formal-wildfire-residual | 5 | 158 | 31.0 |
| plan | 4 | 1 | – |
| robustness | 5 | 28 | – |
| vmas-navigation | 2 | 34 | 16.5 |
| vmas-navigation-mappo | 2 | 35 | 17.3 |
| wildfire | 2 | 41 | 30.8 |
| wildfire-imitate-messages | 2 | 89 | 56.5 |
| wildfire-imitate-pads | 2 | 70 | 37.8 |
| wildfire-imitate-qmix | 2 | 73 | 51.1 |
| wildfire-mappo | 2 | 24 | 12.6 |
| wildfire-scale | 2 | 164 | 79.8 |
| wildfire-targets | 2 | 73 | 38.1 |

**Total: 2,683 job-minutes** (44.7 runner-hours).
