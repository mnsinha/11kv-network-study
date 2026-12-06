"""
Step 4 - IDMT overcurrent protection coordination along the main trunk.

Three relays (IEC 60255 Standard Inverse) at the start of line sections:
  R1: bus 1 -> 2  (substation feeder breaker)
  R2: bus 6 -> 7
  R3: bus 13 -> 14
Laterals are assumed to have their own fuses/relays and are not graded here.

Method
  Pickup Is   = 1.5 x maximum load current through the relay (rounded up to 5 A)
  Sensitivity = minimum 2-ph fault at end of zone / Is  (want >= 1.5)
  Grading     = downstream relay grades first with TMS 0.05; each upstream
                relay operates >= CTI (0.3 s) later at the maximum 3-ph fault
                seen at the downstream relay's location.
Run for OH and UG to show whether conversion changes the settings.
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pandapower.shortcircuit as sc

from network import build_oh, build_ug, run

RESULTS = Path(__file__).resolve().parent.parent / "results"
CTI = 0.3
TMS_MIN = 0.05
# relay name: (line index, own-location bus idx, primary-zone end bus idx, backup-zone end bus idx)
RELAYS = {"R1": (0, 0, 5, 12), "R2": (5, 5, 12, 17), "R3": (12, 12, 17, None)}


def t_si(i, i_s, tms):
    m = i / i_s
    return np.where(m > 1.0, tms * 0.14 / (np.power(m, 0.02) - 1), np.inf)


def tms_needed(i, i_s, t_target):
    return t_target * (math.pow(i / i_s, 0.02) - 1) / 0.14


def study(net, label):
    run(net)
    i_load = {r: net.res_line.i_ka.iloc[v[0]] * 1000 for r, v in RELAYS.items()}
    sc.calc_sc(net, fault="3ph", case="max"); i3 = net.res_bus_sc.ikss_ka.values * 1000
    sc.calc_sc(net, fault="2ph", case="min"); i2 = net.res_bus_sc.ikss_ka.values * 1000

    rows, tms = [], {}
    order = ["R3", "R2", "R1"]
    for k, r in enumerate(order):
        line, loc, end, back = RELAYS[r]
        i_s = math.ceil(1.5 * i_load[r] / 5) * 5
        if k == 0:
            tms[r] = TMS_MIN
            grade_note = "-"
        else:
            down = order[k - 1]
            d_loc = RELAYS[down][1]
            i_f = i3[d_loc]
            t_down = float(t_si(i_f, rows[-1]["Is (A)"], tms[down]))
            tms[r] = max(TMS_MIN, math.ceil(tms_needed(i_f, i_s, t_down + CTI) * 100) / 100)
            grade_note = f"{float(t_si(i_f, i_s, tms[r])) - t_down:.2f} s at {i_f/1000:.2f} kA"
        rows.append({"Case": label, "Relay": r, "Load (A)": round(i_load[r], 1), "Is (A)": i_s,
                     "TMS": tms[r],
                     "Primary sens.": round(i2[end] / i_s, 1),
                     "Backup sens.": round(i2[back] / i_s, 1) if back is not None else None,
                     "t @ close-in 3ph (s)": round(float(t_si(i3[loc], i_s, tms[r])), 2),
                     "Margin over downstream": grade_note})
    return pd.DataFrame(rows[::-1]), i3


oh_tab, oh_i3 = study(build_oh(), "OH")
ug_tab, ug_i3 = study(build_ug(), "UG")
tab = pd.concat([oh_tab, ug_tab], ignore_index=True)
tab.to_csv(RESULTS / "relay_settings.csv", index=False)
print(tab.to_string(index=False))

# Time-current curves, OH case
fig, ax = plt.subplots(figsize=(7, 5))
i = np.logspace(1.5, 4, 400)
for _, r in oh_tab.iterrows():
    ax.plot(i, t_si(i, r["Is (A)"], r["TMS"]), label=f'{r["Relay"]}: Is {r["Is (A)"]} A, TMS {r["TMS"]}')
for name, bus in [("Fault bus 13", 12), ("Fault bus 6", 5)]:
    ax.axvline(oh_i3[bus], ls=":", color="grey")
    ax.text(oh_i3[bus], 8, name, rotation=90, va="top", ha="right", fontsize=8)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(0.05, 10)
ax.set_xlabel("Current (A, at 12.66 kV)"); ax.set_ylabel("Operating time (s)")
ax.set_title("IDMT coordination, overhead feeder (IEC SI)")
ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(RESULTS / "relay_tcc_oh.png", dpi=150)
