import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

df = pd.read_csv("summary.csv")

Path("figures").mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(9, 6))

for file, group in df.groupby("file"):
    group = group.sort_values("threads")

    label = f"{file} ({group['size_gib'].iloc[0]:.2f} GiB)"

    if file == "tc5":
        label += " (provisional)"

    ax.errorbar(
        group["threads"],
        group["mean_time"],
        yerr=group["std_time"],
        marker="o",
        linestyle="--" if file == "tc5" else "-",
        linewidth=1.8,
        capsize=3,
        label=label
    )

ax.set_title("Hash Tree Execution Time vs. Thread Count")
ax.set_xlabel("Number of Threads")
ax.set_ylabel("Mean Execution Time (seconds)")

ax.set_xscale("log", base=2)
ax.set_yscale("log")

thread_counts = sorted(df["threads"].unique())

ax.set_xticks(thread_counts)
ax.set_xticklabels(thread_counts)

ax.grid(True, alpha=0.25)
ax.legend()

fig.tight_layout()

fig.savefig("figures/execution_time.pdf", bbox_inches="tight")
fig.savefig("figures/execution_time.png", dpi=300, bbox_inches="tight")

plt.close(fig)
print("Execution time figure generated successfully.")

fig, ax = plt.subplots(figsize=(9, 6))

for file, group in df.groupby("file"):
    group = group.sort_values("threads")

    label = f"{file} ({group['size_gib'].iloc[0]:.2f} GiB)"

    if file == "tc5":
        label += " (provisional)"

    ax.plot(
        group["threads"],
        group["speedup"],
        marker="o",
        linestyle="--" if file == "tc5" else "-",
        linewidth=1.8,
        label=label
    )

ax.plot(
    thread_counts,
    thread_counts,
    color="black",
    linestyle=":",
    linewidth=2,
    label="Ideal speedup"
)

ax.set_title("Hash Tree Speedup vs. Thread Count")
ax.set_xlabel("Number of Threads")
ax.set_ylabel("Speedup (x)")

ax.set_xscale("log", base=2)
ax.set_xticks(thread_counts)
ax.set_xticklabels(thread_counts)

ax.grid(True, alpha=0.25)
ax.legend()

fig.tight_layout()

fig.savefig("figures/speedup.pdf", bbox_inches="tight")
fig.savefig("figures/speedup.png", dpi=300, bbox_inches="tight")

plt.close(fig)
print("Speedup figure generated successfully.")

def plot_metric(column, title, ylabel, filename):

    fig, ax = plt.subplots(figsize=(9, 6))

    for file, group in df.groupby("file"):
        group = group.sort_values("threads")

        label = f"{file} ({group['size_gib'].iloc[0]:.2f} GiB)"

        if file == "tc5":
            label += " (provisional)"

        ax.plot(
            group["threads"],
            group[column],
            marker="o",
            linestyle="--" if file == "tc5" else "-",
            linewidth=1.8,
            label=label
        )

    ax.set_title(title)
    ax.set_xlabel("Number of Threads")
    ax.set_ylabel(ylabel)

    ax.set_xscale("log", base=2)
    ax.set_xticks(thread_counts)
    ax.set_xticklabels(thread_counts)

    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.25)
    ax.legend()

    fig.tight_layout()

    fig.savefig(f"figures/{filename}.pdf", bbox_inches="tight")
    fig.savefig(f"figures/{filename}.png", dpi=300, bbox_inches="tight")

    plt.close(fig)

    print(f"{filename} figure generated successfully.")

plot_metric(
    "efficiency_percent",
    "Parallel Efficiency vs. Thread Count",
    "Parallel Efficiency (%)",
    "efficiency"
)

plot_metric(
    "throughput_gib_s",
    "Hash Tree Throughput vs. Thread Count",
    "Hash Computation Throughput (GiB/s)",
    "throughput"
)

plot_metric(
    "cv_percent",
    "Runtime Variability vs. Thread Count",
    "Coefficient of Variation (%)",
    "variability"
)
