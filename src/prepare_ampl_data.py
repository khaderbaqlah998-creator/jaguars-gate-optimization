
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "data" / "synthetic" / "arrivals.csv"
OUTPUT = ROOT / "ampl" / "gate_data.dat"

df = pd.read_csv(INPUT)

# Synthetic gate capacities per five-minute interval
capacities = {
    1: 100,
    2: 125,
    3: 100,
    4: 75,
}

# Convert "Gate 1" to numeric ID 1
df["gate_id"] = df["gate"].str.extract(r"(\d+)").astype(int)

pivot = df.pivot(
    index="gate_id",
    columns="interval",
    values="arrivals"
)

assert pivot.shape == (4, 24), "Expected 4 gates and 24 intervals"
assert not pivot.isna().any().any(), "Missing arrival values"
assert (pivot >= 0).all().all(), "Arrivals cannot be negative"
assert int(pivot.to_numpy().sum()) == 8000, "Expected 8000 fans"

with open(OUTPUT, "w", encoding="utf-8") as f:
    f.write("param reroute_limit := 0.20;\n\n")

    f.write("param capacity :=\n")
    for gate, capacity in capacities.items():
        f.write(f"  {gate} {capacity}\n")
    f.write(";\n\n")

    f.write("param arrivals: ")
    f.write(" ".join(str(t) for t in range(1, 25)))
    f.write(" :=\n")

    for gate in range(1, 5):
        values = [
            str(int(pivot.loc[gate, t]))
            for t in range(1, 25)
        ]
        f.write(f"  {gate} " + " ".join(values) + "\n")

    f.write(";\n")

print(f"Created: {OUTPUT}")
print(f"Total synthetic fans: {int(df['arrivals'].sum()):,}")
