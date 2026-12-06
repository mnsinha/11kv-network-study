"""
Step 2 - Impact of overhead-to-underground (OH-to-UG) conversion.

Compares voltage profile, losses and charging current for the same feeder
built as overhead line vs XLPE cable. Assumptions are in network.py.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from network import build_oh, build_ug, run

RESULTS = Path(__file__).resolve().parent.parent / "results"
RESULTS.mkdir(exist_ok=True)

oh, ug = run(build_oh()), run(build_ug())

v = pd.DataFrame({"bus": np.arange(1, 34),
                  "V_OH_pu": oh.res_bus.vm_pu.values,
                  "V_UG_pu": ug.res_bus.vm_pu.values})
v.to_csv(RESULTS / "voltage_oh_vs_ug.csv", index=False)

route_km = oh.line.route_km[oh.line.in_service].sum()
c_total_uf = ug.line.c_nf_per_km[ug.line.in_service].sum() / 1000
v_ll_kv = 12.66
# charging current of all cable sections at nominal voltage: I = V/sqrt(3) * w * C
i_charge_a = v_ll_kv * 1e3 / np.sqrt(3) * 2 * np.pi * 50 * c_total_uf * 1e-6
q_charge_kvar = np.sqrt(3) * v_ll_kv * i_charge_a

def summary(net):
    vm = net.res_bus.vm_pu
    return {"P loss (kW)": round(net.res_line.pl_mw.sum() * 1000, 1),
            "Q loss (kVAr)": round(net.res_line.ql_mvar.sum() * 1000, 1),
            "Vmin (pu)": round(vm.min(), 4),
            "Vmin bus": int(vm.idxmin()) + 1,
            "Buses < 0.95 pu": int((vm < 0.95).sum()),
            "Source Q (MVAr)": round(net.res_ext_grid.q_mvar.iloc[0], 3)}

s = pd.DataFrame({"Overhead": summary(oh), "Underground": summary(ug)})
s.to_csv(RESULTS / "summary_oh_vs_ug.csv")

fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(v.bus, v.V_OH_pu, marker="o", ms=4, label="Overhead")
ax.plot(v.bus, v.V_UG_pu, marker="s", ms=4, label="Underground (XLPE)")
ax.axhline(0.95, ls="--", color="red", lw=1, label="0.95 pu limit")
ax.set_xlabel("Bus number"); ax.set_ylabel("Voltage (pu)")
ax.set_title("Voltage profile before and after OH-to-UG conversion")
ax.grid(alpha=0.3); ax.legend(); fig.tight_layout()
fig.savefig(RESULTS / "voltage_oh_vs_ug.png", dpi=150)

print(s.to_string())
print(f"\nDerived route length : {route_km:.1f} km")
print(f"Total cable charging : {i_charge_a:.1f} A, {q_charge_kvar:.0f} kVAr at {v_ll_kv} kV")
