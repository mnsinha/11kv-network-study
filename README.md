# 11 kV Distribution Network Study: OH-to-UG Conversion

Power-system study of a radial 12.66 kV feeder, done the way an EPC contractor checks a network before converting overhead lines to underground cable: load flow, IEC 60909 fault levels and IDMT protection coordination.

## Key findings
| Result | Overhead | Underground (XLPE) |
| --- | --- | --- |
| Real power loss | 202.7 kW | 164.6 kW (19 % lower) |
| Minimum voltage (bus 18) | 0.9131 pu | 0.9361 pu |
| Buses below 0.95 pu | 21 of 33 | 14 of 33 |
| 3-phase fault at bus 18 | 0.52 kA | 0.67 kA |
| Feeder relay R1 setting | Is 320 A, TMS 0.17 | Is 290 A, TMS 0.20 |

Keeping the overhead relay settings after conversion drops the R1-R2 grading margin to 0.27 s, below the 0.30 s target. **Protection must be re-graded after OH-to-UG conversion.**

Full report: [docs/REPORT.md](docs/REPORT.md)

![Voltage profile](results/voltage_oh_vs_ug.png)

## Steps
| Step | Script | Study |
| --- | --- | --- |
| 1 | `src/01_base_load_flow.py` | Base-case Newton-Raphson load flow (validated: 202.7 kW, 0.913 pu) |
| 2 | `src/02_oh_vs_ug.py` | Voltage, losses and cable charging, OH vs UG |
| 3 | `src/03_short_circuit.py` | Max 3-ph and min 2-ph faults at every bus (IEC 60909) |
| 4 | `src/04_protection_coordination.py` | IEC Standard Inverse grading of 3 relays, CTI 0.3 s |
| 5 | `src/05_report.py` | Writes the study report from the result files |

All assumptions (derived route lengths, cable data, source fault level) are in `src/network.py` and listed in the report.

## How to run
```bash
pip install -r requirements.txt
python run_all.py
```

## Tools
Python, pandapower, pandas, matplotlib.

## Reference
M. E. Baran and F. F. Wu, "Network reconfiguration in distribution systems for loss reduction and load balancing," IEEE Trans. Power Delivery, 1989.
