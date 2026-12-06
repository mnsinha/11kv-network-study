# Study Report: 11 kV Feeder, Overhead-to-Underground Conversion

## 1. Summary
Converting the IEEE 33-bus feeder from overhead line to XLPE cable reduces real power loss from 202.7 kW to 164.6 kW (19 % lower), raises minimum voltage from 0.9131 pu to 0.9361 pu, and cuts buses below 0.95 pu from 21 to 14. Fault levels rise along the feeder (3-phase at bus 18: 0.52 kA to 0.67 kA). If the overhead relay settings are kept, the R1-R2 grading margin falls to 0.27 s and R2-R3 to 0.29 s, below the 0.30 s target, so protection must be re-graded after conversion.

## 2. Network and assumptions
- IEEE 33-bus radial feeder (Baran & Wu 1989), 12.66 kV, 3.715 MW + 2.3 MVAr load.
- Route length per section derived from overhead reactance at 0.35 ohm/km (total about 50.8 km).
- UG cable: Al XLPE, 0.112 ohm/km and 304 nF/km on the trunk (240 mm2), 0.132 ohm/km and 216 nF/km on laterals (95 mm2). Resistance kept equal, to isolate the effect of reactance and charging.
- Source fault level 125 MVA (max) / 100 MVA (min), R/X 0.1, at the 12.66 kV bus.
- Faults per IEC 60909 (pandapower). Single-line-to-ground faults not studied: the test system has no zero-sequence data.

## 3. Load flow: overhead vs underground
| Quantity        |   Overhead |   Underground |
|:----------------|-----------:|--------------:|
| P loss (kW)     |   202.7    |      164.6    |
| Q loss (kVAr)   |   135.1    |     -699      |
| Vmin (pu)       |     0.9131 |        0.9361 |
| Vmin bus        |    18      |       18      |
| Buses < 0.95 pu |    21      |       14      |
| Source Q (MVAr) |     2.435  |        1.601  |

![Voltage profile](../results/voltage_oh_vs_ug.png)

Lower cable reactance reduces the Q*X part of the voltage drop, and cable charging supplies reactive power locally, so the source supplies less reactive power and line currents fall.

## 4. Fault levels
|   bus |   I3ph_max_OH_kA |   I3ph_max_UG_kA |   I2ph_min_OH_kA |   I2ph_min_UG_kA |
|------:|-----------------:|-----------------:|-----------------:|-----------------:|
|     1 |            5.701 |            5.701 |            3.949 |            3.949 |
|     6 |            2.227 |            2.732 |            1.541 |            1.816 |
|    13 |            0.824 |            1.017 |            0.564 |            0.66  |
|    18 |            0.523 |            0.669 |            0.361 |            0.434 |
|    22 |            1.512 |            2.044 |            1.073 |            1.372 |
|    25 |            1.775 |            2.194 |            1.23  |            1.455 |
|    33 |            0.839 |            1.064 |            0.58  |            0.695 |

![Fault levels](../results/fault_levels.png)

## 5. Protection coordination (IEC Standard Inverse, CTI 0.3 s)
| Case   | Relay   |   Load (A) |   Is (A) |   TMS |   Primary sens. |   Backup sens. |   t @ close-in 3ph (s) | Margin over downstream   |
|:-------|:--------|-----------:|---------:|------:|----------------:|---------------:|-----------------------:|:-------------------------|
| OH     | R1      |      210.4 |      320 |  0.17 |             4.8 |            1.8 |                   0.4  | 0.31 s at 2.23 kA        |
| OH     | R2      |       58.4 |       90 |  0.14 |             6.3 |            4   |                   0.3  | 0.33 s at 0.82 kA        |
| OH     | R3      |       21.2 |       35 |  0.05 |            10.3 |          nan   |                   0.11 | -                        |
| UG     | R1      |      191.4 |      290 |  0.2  |             6.3 |            2.3 |                   0.46 | 0.32 s at 2.73 kA        |
| UG     | R2      |       52.4 |       80 |  0.15 |             8.2 |            5.4 |                   0.29 | 0.31 s at 1.02 kA        |
| UG     | R3      |       19   |       30 |  0.05 |            14.5 |          nan   |                   0.1  | -                        |

![TCC](../results/relay_tcc_oh.png)

**Re-check of old settings on the converted feeder:** R1-R2 margin 0.27 s, R2-R3 margin 0.29 s (target 0.30 s). The UG settings in the table restore the margin.

## 6. Recommendations
1. Re-grade feeder protection after any OH-to-UG conversion; do not carry over overhead settings.
2. Check switchgear and cable short-circuit withstand against the higher UG fault levels.
3. Voltage at the feeder end remains below 0.95 pu on 14 buses even after conversion; capacitor placement or reconfiguration (tie switches) is the next study.
4. Obtain zero-sequence data and study earth-fault protection before field implementation.

## 7. Limitations
Derived route lengths, assumed source fault level and equal-resistance cable are modelling assumptions, not field data. Results show trends and method; a real project would use surveyed lengths and manufacturer cable data.
