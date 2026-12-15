"""Draw the JFET self-bias circuit with labels taken from the current inputs."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle


def draw_circuit(vdd: float, rd: float, rs: float, output_path: str) -> str:
    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    ax.set_xlim(0.4, 9.6)
    ax.set_ylim(0.4, 11.2)
    ax.axis("off")
    ax.set_title("N-channel JFET Self-Bias (labels from input)", fontsize=12)

    wire = dict(color="#395f75", linewidth=2.2)
    ax.plot([6, 6], [10.0, 9.0], **wire)
    ax.add_patch(Rectangle((5.7, 7.6), 0.6, 1.4, facecolor="white", edgecolor="#395f75", linewidth=2.2))
    ax.plot([6, 6], [7.6, 6.8], **wire)
    ax.plot([6, 6], [6.8, 4.6], color="#395f75", linewidth=4.0)  # channel D->S

    ax.plot([6, 6], [4.6, 4.2], **wire)
    ax.add_patch(Rectangle((5.7, 2.8), 0.6, 1.4, facecolor="white", edgecolor="#395f75", linewidth=2.2))
    ax.plot([6, 6], [2.8, 1.9], **wire)

    ax.plot([2, 6], [5.7, 5.7], **wire)
    ax.add_patch(Polygon([[5.65, 5.5], [6.0, 5.7], [5.65, 5.9]], closed=True,
                         facecolor="#395f75", edgecolor="#395f75"))
    ax.plot([2, 2], [5.7, 4.6], **wire)
    ax.add_patch(Rectangle((1.7, 3.2), 0.6, 1.4, facecolor="white", edgecolor="#395f75", linewidth=2.2))
    ax.plot([2, 2], [3.2, 1.9], **wire)

    for x in (2, 6):
        ax.plot([x - 0.45, x + 0.45], [1.9, 1.9], **wire)
        ax.plot([x - 0.27, x + 0.27], [1.68, 1.68], **wire)
        ax.plot([x - 0.1, x + 0.1], [1.46, 1.46], **wire)

    ax.text(6, 10.35, f"+VDD = {vdd:g} V", ha="center", fontsize=12, fontweight="bold")
    ax.text(6.45, 8.3, f"RD = {rd:g} kΩ", fontsize=11)
    ax.text(6.45, 3.5, f"RS = {rs:g} kΩ", fontsize=11)
    ax.text(1.0, 3.9, "RG", fontsize=11)
    ax.text(6.45, 6.4, "D", fontsize=11)
    ax.text(6.45, 5.0, "Q1 (N-JFET)", fontsize=10)
    ax.text(6.45, 4.25, "S", fontsize=11)
    ax.text(1.45, 5.85, "G", fontsize=11)
    ax.text(6, 1.0, "GND", ha="center", fontsize=10)
    ax.text(0.7, 10.5, "IG ≈ 0 → VG ≈ 0", fontsize=10, color="#486275")

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path
