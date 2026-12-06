"""
Step 1 - Base-case load flow of the IEEE 33-bus radial distribution feeder.

Network: Baran & Wu 33-bus system (12.66 kV, 3.715 MW + 2.3 MVAr load).
Tool:    pandapower (Newton-Raphson power flow).

Outputs (in results/):
  - bus_voltages_base.csv   : voltage (pu) and angle at every bus
  - line_loading_base.csv   : current, loading %, losses per line
  - voltage_profile_base.png: voltage vs bus number with 0.95 pu limit
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandapower as pp
import pandapower.networks as pn

RESULTS = Path(__file__).resolve().parent.parent / "results"
RESULTS.mkdir(exist_ok=True)

# 1. Build the network
net = pn.case33bw()

# 2. Run Newton-Raphson load flow
pp.runpp(net, algorithm="nr")

# 3. Collect results
bus = net.res_bus[["vm_pu", "va_degree"]].copy()
bus.index.name = "bus"
bus.to_csv(RESULTS / "bus_voltages_base.csv")

lines = net.res_line[["i_ka", "loading_percent", "pl_mw", "ql_mvar"]].copy()
lines.insert(0, "to_bus", net.line.to_bus)
lines.insert(0, "from_bus", net.line.from_bus)
lines.insert(0, "in_service", net.line.in_service)
lines.to_csv(RESULTS / "line_loading_base.csv")

p_loss_kw = net.res_line.pl_mw.sum() * 1000
q_loss_kvar = net.res_line.ql_mvar.sum() * 1000
vmin = bus.vm_pu.min()
vmin_bus = bus.vm_pu.idxmin()
n_low = int((bus.vm_pu < 0.95).sum())

# 4. Plot voltage profile
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(bus.index + 1, bus.vm_pu, marker="o", ms=4)
ax.axhline(0.95, ls="--", color="red", lw=1, label="0.95 pu limit")
ax.set_xlabel("Bus number")
ax.set_ylabel("Voltage (pu)")
ax.set_title("IEEE 33-bus feeder - base case voltage profile")
ax.grid(alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(RESULTS / "voltage_profile_base.png", dpi=150)

# 5. Summary
print("=== Base case summary ===")
print(f"Total load        : {net.load.p_mw.sum():.3f} MW, {net.load.q_mvar.sum():.3f} MVAr")
print(f"Real power loss   : {p_loss_kw:.1f} kW")
print(f"Reactive loss     : {q_loss_kvar:.1f} kVAr")
print(f"Minimum voltage   : {vmin:.4f} pu at bus {vmin_bus + 1}")
print(f"Buses below 0.95  : {n_low} of {len(bus)}")
