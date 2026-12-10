
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Preliminary RAGAS scores: 5 questions per variant
variants = ["Variant A", "Variant B", "Variant C"]

metrics = {
    "Faithfulness": [0.7600, 0.6000, 1.0000],
    "Answer relevancy": [0.7165, 0.8229, 0.8201],
    "Context precision": [0.9167, 1.0000, 1.0000],
    "Context recall": [1.0000, 1.0000, 1.0000]
}

x = np.arange(len(variants))
width = 0.19

fig, ax = plt.subplots(figsize=(11, 6))

for i, (metric, scores) in enumerate(metrics.items()):
    bars = ax.bar(
        x + (i - 1.5) * width,
        scores,
        width,
        label=metric
    )
    ax.bar_label(
        bars,
        fmt="%.2f",
        fontsize=8,
        padding=2
    )

ax.set_title(
    "Preliminary RAGAS Comparison (5 Questions per Variant)"
)
ax.set_ylabel("Score")
ax.set_xlabel("Retrieval Configuration")
ax.set_xticks(x)
ax.set_xticklabels(variants)
ax.set_ylim(0, 1.18)
ax.legend(loc="lower right")
ax.grid(axis="y", alpha=0.25)

plt.tight_layout()

output = (
    Path(__file__).resolve().parent
    / "results"
    / "preliminary_ragas_comparison.png"
)

plt.savefig(output, dpi=200)
print("Chart saved:", output)

plt.show()
