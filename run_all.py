"""Run the full study: steps 1-5 in order."""
import runpy, sys
from pathlib import Path
src = Path(__file__).parent / "src"
sys.path.insert(0, str(src))
for step in ["01_base_load_flow", "02_oh_vs_ug", "03_short_circuit",
             "04_protection_coordination", "05_report"]:
    print(f"\n##### {step} #####")
    runpy.run_path(str(src / f"{step}.py"), run_name="__main__")
