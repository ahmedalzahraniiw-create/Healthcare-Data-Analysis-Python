import argparse
from pathlib import Path

import matplotlib
import pandas as pd

parser = argparse.ArgumentParser(description="DS231 project analysis")
parser.add_argument("--show-plot", action="store_true", help="Open the chart in a window")
args = parser.parse_args()

# Save the chart without blocking the terminal; use --show-plot to open it.
if not args.show_plot:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt

# 1. Load the selected dataset (skip the first header row)
folder = Path(__file__).resolve().parent
csv_file = folder / "Medical Emergency Encounters in MoH Hospitals.csv"
if not csv_file.exists():
    csv_file = folder / "f" / "Medical Emergency Encounters in MoH Hospitals.csv"
if not csv_file.exists():
    # This copy is inside f / new folder / new folder; the CSV is in f.
    csv_file = folder.parent.parent / "Medical Emergency Encounters in MoH Hospitals.csv"

if not csv_file.exists():
    raise FileNotFoundError(
        "Place 'Medical Emergency Encounters in MoH Hospitals.csv' "
        "beside this Python file, in its f folder, or two folders above it."
    )

df = pd.read_csv(csv_file, header=1)

# Rename columns for clarity and consistency
df.columns = [
    "Total Cases",
    "Drug Intoxication",
    "Chemical Intoxication",
    "Unknown Intoxication",
    "Male",
    "Female",
    "Saudi",
    "Non-Saudi",
    "Region"
]

# Remove the summary row to keep the 20 health regions
df = df[df["Region"].str.strip().str.lower() != "total"].reset_index(drop=True)

# Convert numeric columns to numbers
for col in df.columns[:-1]:
    df[col] = pd.to_numeric(df[col])

# 2. Display the first five records
print("--- First 5 Records ---")
print(df.head().to_string(index=False))

# 3. Display the number of rows and columns
print("\n--- Dataset Dimensions ---")
print(f"Number of Rows: {df.shape[0]}")
print(f"Number of Columns: {df.shape[1]}")

# 4. Use a loop and if statement to compare regions with the average
mean_cases = df["Total Cases"].mean()
print(f"\n--- Regions Analysis (Average Cases = {mean_cases:.2f}) ---")

regions_above_average = []
for index, row in df.iterrows():
    if row["Total Cases"] > mean_cases:
        status = "Above average"
        regions_above_average.append(row["Region"])
    else:
        status = "At or below average"
    print(f"{row['Region']}: {row['Total Cases']} cases -> {status}")

print(f"\nNumber of regions above average: {len(regions_above_average)}")

# 5. Create a bar chart and save the image
df_sorted = df.sort_values(by="Total Cases", ascending=False)

plt.figure(figsize=(12, 6))
plt.bar(df_sorted["Region"], df_sorted["Total Cases"])
plt.axhline(mean_cases, linestyle="--", label="Average")

plt.title("Drug and Chemical Intoxication Cases by Health Region")
plt.xlabel("Health Region")
plt.ylabel("Total Cases")
plt.xticks(rotation=55, ha="right")
plt.legend()
plt.tight_layout()

chart_file = folder / "DS231_Chart.png"
plt.savefig(chart_file, dpi=180)
print(f"\nChart saved as: {chart_file.name}")
if args.show_plot:
    plt.show()
else:
    plt.close()
print("Program finished successfully!")
