
from pathlib import Path

import numpy as np
import pandas as pd

# Synthetic assumptions (not actual Jaguars data)
TOTAL_FANS = 8000
NUM_GATES = 4
INTERVAL_MINUTES = 5
TOTAL_MINUTES = 120

# Percentage of fans initially arriving at each gate
GATE_SHARES = np.array([0.35, 0.30, 0.20, 0.15])

# Make synthetic results reproducible
rng = np.random.default_rng(42)

# Create 24 five-minute time intervals
num_intervals = TOTAL_MINUTES // INTERVAL_MINUTES
time_intervals = np.arange(num_intervals)

# Create an arrival pattern with more fans arriving closer to kickoff
peak = 17
spread = 5

arrival_weights = np.exp(
    -0.5 * ((time_intervals - peak) / spread) ** 2
)

arrival_weights = arrival_weights / arrival_weights.sum()

# Generate total fans for each interval
fans_per_interval = rng.multinomial(
    TOTAL_FANS,
    arrival_weights
)

# Divide fans among four gates
records = []

for interval, total_arrivals in enumerate(fans_per_interval):
    gate_arrivals = rng.multinomial(
        total_arrivals,
        GATE_SHARES
    )

    for gate_index, arrivals in enumerate(gate_arrivals):
        records.append({
            "interval": interval + 1,
            "minutes_before_kickoff": TOTAL_MINUTES - interval * INTERVAL_MINUTES,
            "gate": f"Gate {gate_index + 1}",
            "arrivals": int(arrivals)
        })

# Convert records to a table
df = pd.DataFrame(records)

# Save the file inside the project
project_root = Path(__file__).resolve().parents[1]
output_path = project_root / "data" / "synthetic" / "arrivals.csv"

output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print(f"Saved synthetic data to: {output_path}")
print(f"Total fans generated: {df['arrivals'].sum():,}")
print(df.head(12))
