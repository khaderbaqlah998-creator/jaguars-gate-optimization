
from pathlib import Path
import pandas as pd

# Project directories
ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / "data" / "synthetic" / "arrivals.csv"
OUTPUT_FILE = ROOT / "results" / "baseline_results.csv"

# Synthetic processing capacity (fans per minute)
GATE_CAPACITY = {
    "Gate 1": 20,
    "Gate 2": 25,
    "Gate 3": 20,
    "Gate 4": 15,
}

INTERVAL_MINUTES = 5

# Load synthetic arrival data
df = pd.read_csv(INPUT_FILE)

results = []

# Calculate queues for each gate
for gate, gate_data in df.groupby("gate"):
    gate_data = gate_data.sort_values("interval")

    queue = 0
    capacity = GATE_CAPACITY[gate] * INTERVAL_MINUTES

    for _, row in gate_data.iterrows():
        arrivals = int(row["arrivals"])

        # Fans processed during this interval
        processed = min(queue + arrivals, capacity)

        # Fans remaining in line
        queue = queue + arrivals - processed

        # Approximate waiting time during this interval
        queue_time = queue * INTERVAL_MINUTES

        results.append({
            "gate": gate,
            "interval": int(row["interval"]),
            "arrivals": arrivals,
            "processed": processed,
            "queue_remaining": queue,
            "queue_time_minutes": queue_time,
        })

# Convert results into a DataFrame
results_df = pd.DataFrame(results)

# Save results
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
results_df.to_csv(OUTPUT_FILE, index=False)

# Summary by gate
summary = (
    results_df.groupby("gate")
    .agg(
        total_arrivals=("arrivals", "sum"),
        total_processed=("processed", "sum"),
        maximum_queue=("queue_remaining", "max"),
        final_queue=("queue_remaining", "last"),
        total_queue_time=("queue_time_minutes", "sum"),
    )
)

# Overall metrics
total_fans = results_df["arrivals"].sum()
total_processed = results_df["processed"].sum()
fans_waiting = summary["final_queue"].sum()
total_queue_time = results_df["queue_time_minutes"].sum()

# Approximate average waiting time accumulated before kickoff
average_wait = total_queue_time / total_fans

# Display results
print("\nBASELINE RESULTS")
print("-------------------------------------------")
print(summary.to_string())

print("\nOVERALL METRICS")
print("-------------------------------------------")
print(f"Total fans: {total_fans:,}")
print(f"Total fans processed: {total_processed:,}")
print(f"Fans still waiting at kickoff: {fans_waiting:,}")
print(f"Total queue time: {total_queue_time:,.0f} fan-minutes")
print(f"Average queue time per fan: {average_wait:.2f} minutes")
print(f"\nResults saved to: {OUTPUT_FILE}")
