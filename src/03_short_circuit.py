"""
Step 3 - Short-circuit study per IEC 60909.

Maximum 3-phase fault (for breaker/cable withstand) and minimum 2-phase fault
(for protection sensitivity) at every bus, for OH and UG construction.
Single-line-to-ground faults need zero-sequence data that the IEEE 33-bus
system does not provide, so they are left out rather than guessed.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pandapower.shortcircuit as sc

from network import build_oh, build_ug

RESULTS = Path(__file__).resolve().parent.parent / "results"


def faults(net):
    sc.calc_sc(net, fault="3ph", case="max")
    i3_max = net.res_bus_sc.ikss_ka.values.copy()
    sc.calc_sc(net, fault="2ph", case="min")
    i2_min = net.res_bus_sc.ikss_ka.values.copy()
    return i3_max, i2_min


oh3, oh2 = faults(build_oh())
ug3, ug2 = faults(build_ug())

df = pd.DataFrame({"bus": np.arange(1, 34),
                   "I3ph_max_OH_kA": oh3.round(3), "I3ph_max_UG_kA": ug3.round(3),
                   "I2ph_min_OH_kA": oh2.round(3), "I2ph_min_UG_kA": ug2.round(3)})
df.to_csv(RESULTS / "fault_levels.csv", index=False)

fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(df.bus, df.I3ph_max_OH_kA, marker="o", ms=4, label="3-ph max, OH")
ax.plot(df.bus, df.I3ph_max_UG_kA, marker="s", ms=4, label="3-ph max, UG")
ax.plot(df.bus, df.I2ph_min_OH_kA, ls="--", label="2-ph min, OH")
ax.plot(df.bus, df.I2ph_min_UG_kA, ls="--", label="2-ph min, UG")
ax.set_yscale("log"); ax.set_xlabel("Bus number"); ax.set_ylabel("Fault current (kA)")
ax.set_title("Fault levels along the feeder (IEC 60909)")
ax.grid(alpha=0.3, which="both"); ax.legend(); fig.tight_layout()
fig.savefig(RESULTS / "fault_levels.png", dpi=150)

for b in [1, 6, 13, 18, 33]:
    r = df.iloc[b - 1]
    print(f"Bus {b:2d}: 3ph max OH {r.I3ph_max_OH_kA:.2f} kA, UG {r.I3ph_max_UG_kA:.2f} kA | "
          f"2ph min OH {r.I2ph_min_OH_kA:.2f} kA, UG {r.I2ph_min_UG_kA:.2f} kA")
