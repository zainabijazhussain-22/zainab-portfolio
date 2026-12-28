"""How has Pakistan's electricity mix changed since 2000?

Run:  python analyse.py
Reads data/pakistan-electricity.csv, writes output/summary.json and output/mix.png
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SOURCES = ["coal", "gas", "oil", "hydro", "nuclear", "wind", "solar", "other_renewable"]


def load(path):
    """Read the CSV and keep only years where every source is reported."""
    raw = pd.read_csv(path)
    raw = raw.rename(columns={f"{s}_electricity": s for s in SOURCES})
    complete = raw.dropna(subset=SOURCES).set_index("year")
    return raw, complete


def mix_gap(data):
    """Largest difference (TWh) between the sum of sources and the reported total."""
    return float((data[SOURCES].sum(axis=1) - data["electricity_generation"]).abs().max())


def shares(data):
    """Each source as a percentage of that year's generation."""
    return data[SOURCES].div(data[SOURCES].sum(axis=1), axis=0) * 100


def summarise(raw, data):
    pct = shares(data)
    first, last = int(data.index.min()), int(data.index.max())
    fossil = pct[["coal", "gas", "oil"]].sum(axis=1)
    growth = data.loc[last, "electricity_generation"] - data.loc[last - 5, "electricity_generation"]
    solar_growth = data.loc[last, "solar"] - data.loc[last - 5, "solar"]
    return {
        "rows_in_file": len(raw),
        "rows_dropped_incomplete": len(raw) - len(data),
        "first_year": first,
        "last_year": last,
        "largest_mix_gap_twh": round(mix_gap(data), 3),
        "generation_twh": {str(y): float(data.loc[y, "electricity_generation"]) for y in (first, last)},
        "solar_share_pct": {str(y): round(float(pct.loc[y, "solar"]), 1) for y in (2015, 2020, last)},
        "fossil_share_pct": {str(y): round(float(fossil.loc[y]), 1) for y in (first, 2010, 2020, last)},
        "oil_peak_year": int(data["oil"].idxmax()),
        "solar_part_of_5yr_growth_pct": round(float(solar_growth / growth * 100), 1),
        "carbon_intensity": {str(y): float(data.loc[y, "carbon_intensity_elec"]) for y in (first, 2017, last)},
    }


def plot(data, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.stackplot(data.index, data[SOURCES].T.values, labels=[s.replace("_", " ") for s in SOURCES])
    ax.set(title="Electricity generation in Pakistan by source", ylabel="TWh", xlim=(data.index.min(), data.index.max()))
    ax.legend(loc="upper left", ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


if __name__ == "__main__":
    raw, data = load(HERE / "data" / "pakistan-electricity.csv")
    result = summarise(raw, data)
    out = HERE / "output"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    plot(data, out / "mix.png")
    print(json.dumps(result, indent=2))
