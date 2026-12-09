
from pathlib import Path
import pandas as pd
from amplpy import AMPL

ROOT = Path(__file__).resolve().parents[1]

ampl = AMPL()

# Load model and synthetic data
ampl.read(str(ROOT / "ampl" / "gate_model.mod"))
ampl.readData(str(ROOT / "ampl" / "gate_data.dat"))

ampl.option["solver"] = "highs"

results = []

# Compare no rerouting versus 20% rerouting
for reroute_limit in [0.0, 0.20]:

    ampl.param["reroute_limit"] = reroute_limit

    ampl.solve()

    total_queue_time = ampl.getObjective(
        "TotalQueueTime"
    ).value()

    final_queue = ampl.getValue(
        "sum {g in GATES} queue[g,24]"
    )

    redirected = ampl.getValue(
        "sum {i in GATES, j in GATES, t in TIMES: i != j} x[i,j,t]"
    )

    results.append({
        "scenario": f"{int(reroute_limit * 100)}% rerouting",
        "queue_time": total_queue_time,
        "fans_waiting_at_kickoff": final_queue,
        "fans_redirected": redirected,
    })

df = pd.DataFrame(results)

print("\nBASELINE VS OPTIMIZED")
print("-------------------------------------")
print(df.to_string(index=False))

baseline = df.iloc[0]
optimized = df.iloc[1]

reduction = (
    baseline["queue_time"] - optimized["queue_time"]
)

percentage = (
    reduction / baseline["queue_time"] * 100
)

print("\nOPTIMIZATION RESULTS")
print("-------------------------------------")
print(f"Queue time saved: {reduction:,.0f} fan-minutes")
print(f"Queue time reduction: {percentage:.2f}%")

# Save comparison
output = ROOT / "results" / "model_comparison.csv"
output.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output, index=False)

print(f"\nSaved results to: {output}")
