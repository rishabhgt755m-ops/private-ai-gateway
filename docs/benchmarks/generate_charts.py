"""Regenerate measured benchmark figures without reconstructing unknown per-run values.

Requires matplotlib. Run from anywhere: python docs/benchmarks/generate_charts.py
"""
import csv
from pathlib import Path
from statistics import mean
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
with (ROOT / "benchmark-results.csv").open(newline="", encoding="utf-8") as f:
    runs = list(csv.DictReader(f))
with (ROOT / "aggregate-results.csv").open(newline="", encoding="utf-8") as f:
    agg = {row["model"]: row for row in csv.DictReader(f)}
models = ["llama3.2:latest", "qwen2.5:7b"]
labels = ["Llama 3.2 (3B)", "Qwen 2.5 (7B)"]
series = [
    ("generation-throughput", "Generation throughput", "tokens/second",
     [mean(float(r["generation_tokens_per_second"]) for r in runs if r["model"] == m) for m in models]),
    ("response-duration", "Ollama response duration", "seconds",
     [float(agg[m]["mean_ollama_total_seconds"]) for m in models]),
    ("observed-gpu-memory", "Highest sampled GPU device memory", "MiB",
     [float(agg[m]["highest_observed_gpu_device_mib"]) for m in models]),
]
for filename, title, units, values in series:
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    bars = ax.bar(labels, values, width=.52)
    ax.set_title(title)
    ax.set_ylabel(units)
    ax.set_ylim(0, max(values)*1.20)
    ax.spines["right"].set_visible(False)
    ax.spines["top"].set_visible(False)
    for rect, value in zip(bars, values):
        ax.text(rect.get_x()+rect.get_width()/2, rect.get_height()+max(values)*.035,
                f"{value:.0f}" if units=="MiB" else f"{value:.2f}", ha="center")
    fig.tight_layout()
    fig.savefig(OUT / (filename+".svg"))
    plt.close(fig)
