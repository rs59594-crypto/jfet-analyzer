"""Plot ID(mA) vs VGS(V); optionally overlay self-bias load line and Q point."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from jfet_model import drain_current, transfer_curve


def plot_transfer(
    idss: float,
    vp: float,
    output_path: str,
    load_rs: float | None = None,
    q_point: tuple[float, float] | None = None,
) -> str:
    points = transfer_curve(idss, vp)
    vgs = [p.vgs for p in points]
    ids = [p.id for p in points]

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.plot(vgs, ids, color="#07766e", linewidth=2.2, label="Shockley model")

    for fraction in (0.3, 0.5):
        v = fraction * vp
        p = drain_current(idss, vp, v)
        ax.scatter([v], [p.id], s=55, zorder=5, label=f"{fraction:g} VP = {v:g} V")

    if load_rs is not None:
        ax.plot(
            [vp, 0.0],
            [-vp / load_rs, 0.0],
            color="#a65a2c",
            linewidth=2.0,
            linestyle="--",
            label=f"Self-bias load ID = -VGS/RS (RS={load_rs:g} kΩ)",
        )

    if q_point is not None:
        ax.scatter([q_point[0]], [q_point[1]], s=110, color="#c43d3d", zorder=6,
                   label=f"Q ({q_point[0]:.3f} V, {q_point[1]:.3f} mA)")

    ax.set_xlabel("V_GS (V)")
    ax.set_ylabel("I_D (mA)")
    ax.set_title(f"JFET Transfer Characteristic (IDSS={idss:g} mA, VP={vp:g} V)")
    ax.grid(True, alpha=0.3)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path
