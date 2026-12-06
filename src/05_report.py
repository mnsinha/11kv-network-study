"""
Step 5 - Write the study report (docs/REPORT.md) from the result files.
Run steps 1-4 first. Every number in the report comes from results/.
"""
from pathlib import Path

import pandas as pd
import pandapower.shortcircuit as sc

from network import (build_oh, build_ug, OH_X_OHM_PER_KM, SOURCE_SC_MAX_MVA,
                     SOURCE_SC_MIN_MVA, UG_TRUNK, UG_LATERAL)

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"

s = pd.read_csv(R / "summary_oh_vs_ug.csv", index_col=0)
f = pd.read_csv(R / "fault_levels.csv")
rel = pd.read_csv(R / "relay_settings.csv")


def t_si(i, i_s, tms):
    return tms * 0.14 / ((i / i_s) ** 0.02 - 1)


# Old (OH) settings left unchanged on the converted (UG) feeder
oh = rel[rel.Case == "OH"].set_index("Relay")
net = build_ug(); sc.calc_sc(net, fault="3ph", case="max")
i3 = net.res_bus_sc.ikss_ka.values * 1000
m23 = t_si(i3[12], oh.at["R2", "Is (A)"], oh.at["R2", "TMS"]) - t_si(i3[12], oh.at["R3", "Is (A)"], oh.at["R3", "TMS"])
m12 = t_si(i3[5], oh.at["R1", "Is (A)"], oh.at["R1", "TMS"]) - t_si(i3[5], oh.at["R2", "Is (A)"], oh.at["R2", "TMS"])

loss_oh, loss_ug = s.at["P loss (kW)", "Overhead"], s.at["P loss (kW)", "Underground"]
v_oh, v_ug = s.at["Vmin (pu)", "Overhead"], s.at["Vmin (pu)", "Underground"]
n_oh, n_ug = int(s.at["Buses < 0.95 pu", "Overhead"]), int(s.at["Buses < 0.95 pu", "Underground"])
b = lambda n: f.iloc[n - 1]
_oh = build_oh()
route_km = _oh.line.route_km[_oh.line.in_service].sum()

def md(df):
    return df.to_markdown(index=False)

report = f"""# Study Report: 11 kV Feeder, Overhead-to-Underground Conversion

## 1. Summary
Converting the IEEE 33-bus feeder from overhead line to XLPE cable reduces real power loss from {loss_oh:.1f} kW to {loss_ug:.1f} kW ({(loss_oh-loss_ug)/loss_oh*100:.0f} % lower), raises minimum voltage from {v_oh:.4f} pu to {v_ug:.4f} pu, and cuts buses below 0.95 pu from {n_oh} to {n_ug}. Fault levels rise along the feeder (3-phase at bus 18: {b(18).I3ph_max_OH_kA:.2f} kA to {b(18).I3ph_max_UG_kA:.2f} kA). If the overhead relay settings are kept, the R1-R2 grading margin falls to {m12:.2f} s and R2-R3 to {m23:.2f} s, below the 0.30 s target, so protection must be re-graded after conversion.

## 2. Network and assumptions
- IEEE 33-bus radial feeder (Baran & Wu 1989), 12.66 kV, 3.715 MW + 2.3 MVAr load.
- Route length per section derived from overhead reactance at {OH_X_OHM_PER_KM} ohm/km (total about {route_km:.1f} km).
- UG cable: Al XLPE, {UG_TRUNK['x']} ohm/km and {UG_TRUNK['c_nf']:.0f} nF/km on the trunk (240 mm2), {UG_LATERAL['x']} ohm/km and {UG_LATERAL['c_nf']:.0f} nF/km on laterals (95 mm2). Resistance kept equal, to isolate the effect of reactance and charging.
- Source fault level {SOURCE_SC_MAX_MVA:.0f} MVA (max) / {SOURCE_SC_MIN_MVA:.0f} MVA (min), R/X 0.1, at the 12.66 kV bus.
- Faults per IEC 60909 (pandapower). Single-line-to-ground faults not studied: the test system has no zero-sequence data.

## 3. Load flow: overhead vs underground
{md(s.reset_index().rename(columns={'index': 'Quantity'}))}

![Voltage profile](../results/voltage_oh_vs_ug.png)

Lower cable reactance reduces the Q*X part of the voltage drop, and cable charging supplies reactive power locally, so the source supplies less reactive power and line currents fall.

## 4. Fault levels
{md(f[f.bus.isin([1, 6, 13, 18, 22, 25, 33])])}

![Fault levels](../results/fault_levels.png)

## 5. Protection coordination (IEC Standard Inverse, CTI 0.3 s)
{md(rel)}

![TCC](../results/relay_tcc_oh.png)

**Re-check of old settings on the converted feeder:** R1-R2 margin {m12:.2f} s, R2-R3 margin {m23:.2f} s (target 0.30 s). The UG settings in the table restore the margin.

## 6. Recommendations
1. Re-grade feeder protection after any OH-to-UG conversion; do not carry over overhead settings.
2. Check switchgear and cable short-circuit withstand against the higher UG fault levels.
3. Voltage at the feeder end remains below 0.95 pu on {n_ug} buses even after conversion; capacitor placement or reconfiguration (tie switches) is the next study.
4. Obtain zero-sequence data and study earth-fault protection before field implementation.

## 7. Limitations
Derived route lengths, assumed source fault level and equal-resistance cable are modelling assumptions, not field data. Results show trends and method; a real project would use surveyed lengths and manufacturer cable data.
"""
(ROOT / "docs" / "REPORT.md").write_text(report)
print("Wrote docs/REPORT.md")
