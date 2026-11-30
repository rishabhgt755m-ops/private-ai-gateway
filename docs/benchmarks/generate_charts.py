"""Regenerate benchmark figures from the reviewed per-run speed data and aggregate measurements.

Run: python3 -m pip install matplotlib
     python3 docs/benchmarks/generate_charts.py

The recorded *per-run* duration and GPU memory values were not retained in the
reviewed public dataset. Those aggregate values are represented only as
aggregates, not reconstructed per-run measurements.
"""
import csv
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)
with (ROOT / "benchmark-results.csv").open(newline="", encoding="utf-8") as f:
    per_run = list(csv.DictReader(f))
with (ROOT / "aggregate-results.csv").open(newline="", encoding="utf-8") as f:
    aggregate = {r["model"]: r for r in csv.DictReader(f)}

labels = {
    "llama3.2:latest": "Llama 3.2 (3B)",
    "qwen2.5:7b": "Qwen 2.5 (7B)",
}
metrics = (
    ("generation-throughput", "Generation throughput", "tokens/second",
     lambda model: mean(float(r["generation_tokens_per_second"]) for r in per_run if r["model"] == model)),
    ("response-duration", "Ollama total response duration", "seconds",
     lambda model: float(aggregate[model]["mean_ollama_total_seconds"])),
    ("observed-gpu-memory", "Highest observed GPU device memory", "MiB",
     lambda model: float(aggregate[model]["highest_observed_gpu_device_mib"])),
)
for filename, title, unit, measure in metrics:
    names = list(labels)
    values = [measure(name) for name in names]
    fig, ax = plt.subplots(figsize=(7.5, 4.1))
    bars = ax.bar([labels[name] for name in names], values, width=0.5)
    ax.set_title(title)
    ax.set_ylabel(unit)
    ax.set_ylim(0, max(values) * 1.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, value in zip(bars, values):
        label = f"{value:.0f}" if unit == "MiB" else f"{value:.2f}"
        ax.annotate(label, (bar.get_x() + bar.get_width()/2, value),
                    xytext=(0, 5), textcoords="offset points", ha="center")
    fig.tight_layout()
    fig.savefig(FIGURES / f"{filename}.svg")
    fig.savefig(FIGURES / f"{filename}.png", dpi=160)
    plt.close(fig)
print(f"Created {len(metrics)} figures in {FIGURES}")
