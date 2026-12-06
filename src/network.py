"""
Shared network builders and study assumptions.

The IEEE 33-bus data gives each section as a lumped impedance (length 1 km).
To compare overhead (OH) and underground (UG) construction we need route lengths,
so they are derived from the OH reactance. Every assumption is listed here so it
can be stated in the report and questioned in an interview.
"""
import pandapower as pp
import pandapower.networks as pn

# ---- Assumptions --------------------------------------------------------
OH_X_OHM_PER_KM = 0.35      # typical 11 kV overhead line reactance -> route length = x / 0.35
# UG cable: XLPE, aluminium (pandapower std types NA2XS2Y ... 12/20 kV)
UG_TRUNK = {"x": 0.112, "c_nf": 304.0}   # 1x240 mm2 on the main trunk (buses 0-17)
UG_LATERAL = {"x": 0.132, "c_nf": 216.0} # 1x95 mm2 on laterals
# Conductor resistance is kept equal in both cases (UG cable sized for the same
# resistance), so the comparison isolates the effect of lower reactance and
# cable charging capacitance.

# Source (upstream 33/11 kV substation) short-circuit level at the 12.66 kV bus
SOURCE_SC_MAX_MVA = 125.0   # assumed: ~10 MVA transformer, ~8 % impedance
SOURCE_SC_MIN_MVA = 100.0
SOURCE_RX = 0.1
LINE_ENDTEMP_C = 80.0       # conductor temperature for minimum fault (IEC 60909)

TRUNK_LINES = list(range(0, 17))   # line indices 0..16 form the path bus 0 -> bus 17


def _add_sc_data(net):
    net.ext_grid["s_sc_max_mva"] = SOURCE_SC_MAX_MVA
    net.ext_grid["s_sc_min_mva"] = SOURCE_SC_MIN_MVA
    net.ext_grid["rx_max"] = SOURCE_RX
    net.ext_grid["rx_min"] = SOURCE_RX
    net.line["endtemp_degree"] = LINE_ENDTEMP_C
    return net


def build_oh():
    """Original feeder: overhead lines, no charging capacitance."""
    net = pn.case33bw()
    net.line["route_km"] = net.line.x_ohm_per_km / OH_X_OHM_PER_KM
    return _add_sc_data(net)


def build_ug():
    """Same feeder after OH-to-UG conversion of every in-service section."""
    net = build_oh()
    for idx in net.line.index[net.line.in_service]:
        km = net.line.at[idx, "route_km"]
        cable = UG_TRUNK if idx in TRUNK_LINES else UG_LATERAL
        # r_ohm_per_km unchanged (see assumption above); length_km stays 1, so
        # each value below is the section's total X and C
        net.line.at[idx, "x_ohm_per_km"] = cable["x"] * km
        net.line.at[idx, "c_nf_per_km"] = cable["c_nf"] * km
    return net


def run(net):
    pp.runpp(net, algorithm="nr", numba=False)
    return net
