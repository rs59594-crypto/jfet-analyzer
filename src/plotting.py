"""Matplotlib plots for Lab 06 (base64 PNG, units mA/V)."""

from __future__ import annotations

import base64
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from fet import Inputs, Result, device_current, transfer_samples


def _fig_to_base64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def plot_transfer_bias(inp: Inputs, res: Result) -> str:
    samples = transfer_samples(inp.device, inp.idss, inp.vp, inp.vt, inp.k)
    xs = [p[0] for p in samples]
    ys = [p[1] for p in samples]

    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    ax.plot(xs, ys, color="#07766e", linewidth=2.2, label="Device transfer curve")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)

    # Bias relation
    if inp.bias == "fixed":
        ax.axvline(res.vgsq, color="#bd7332", linewidth=2.0, linestyle="--", label=f"Fixed bias: V_GS = {res.vgsq:g} V")
    elif inp.bias in ("self", "voltage_divider"):
        # ID = (VG - VGS)/RS
        vg = res.vg_node
        v_left = min(xs)
        v_right = max(xs)
        y_left = (vg - v_left) / inp.rs
        y_right = (vg - v_right) / inp.rs
        label = f"Bias line: I_D = (V_G - V_GS)/R_S = ({vg:.4g} - V_GS)/{inp.rs:g}"
        ax.plot([v_left, v_right], [y_left, y_right], color="#bd7332", linewidth=2.0, linestyle="--", label=label)
    elif inp.bias == "drain_feedback":
        # ID = (VDD - VGS)/RD
        v_left = min(xs)
        v_right = max(xs)
        y_left = (inp.vdd - v_left) / inp.rd
        y_right = (inp.vdd - v_right) / inp.rd
        label = f"Feedback line: I_D = (V_DD - V_GS)/R_D = ({inp.vdd:g} - V_GS)/{inp.rd:g}"
        ax.plot([v_left, v_right], [y_left, y_right], color="#bd7332", linewidth=2.0, linestyle="--", label=label)

    # Q point
    ax.scatter([res.vgsq], [res.idq], s=90, color="#c43d3d", zorder=6,
               label=f"Q ({res.vgsq:.4g} V, {res.idq:.4g} mA)")

    # markers for JFET/dMOS reference points
    if inp.device in ("jfet", "dmos"):
        for frac in (0.3, 0.5):
            v = frac * inp.vp
            i = device_current(inp.device, inp.idss, inp.vp, inp.vt, inp.k, v)
            ax.scatter([v], [i], s=35, color="#486275", zorder=4)
            ax.annotate(f"{frac:g}VP", (v, i), textcoords="offset points", xytext=(4, 4), fontsize=8)

    ax.set_xlabel("V_GS (V)")
    ax.set_ylabel("I_D (mA)")
    title_dev = {"jfet": "JFET", "dmos": "d-MOSFET", "emos": "e-MOSFET"}[inp.device]
    ax.set_title(f"Transfer Curve × Bias Relation ({title_dev})")
    ax.grid(True, alpha=0.3)
    # keep y sensible
    y_max = max(max(ys), res.idq, 1.0)
    ax.set_ylim(bottom=min(-0.5, -y_max * 0.05), top=y_max * 1.25)
    ax.legend(fontsize=7.5, loc="best")
    fig.tight_layout()
    return _fig_to_base64(fig)


def plot_load_line(inp: Inputs, res: Result) -> str:
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    # DC load line: VDS = VDD - ID*(RD+RS) => ID = (VDD - VDS)/(RD+RS)
    r_total = inp.rd + inp.rs
    id_sat = inp.vdd / r_total if r_total > 0 else 0.0

    ax.plot([0, inp.vdd], [id_sat, 0], color="#4a6c9f", linewidth=2.2,
            label=f"DC load line: V_DS = V_DD - I_D(R_D+R_S) = {inp.vdd:g} - I_D({r_total:g})")
    ax.scatter([res.vdsq], [res.idq], s=90, color="#c43d3d", zorder=6,
               label=f"Q ({res.vdsq:.4g} V, {res.idq:.4g} mA)")
    # guide lines
    ax.plot([res.vdsq, res.vdsq], [0, res.idq], color="#8095a2", linestyle=":", linewidth=1.2)
    ax.plot([0, res.vdsq], [res.idq, res.idq], color="#8095a2", linestyle=":", linewidth=1.2)

    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("V_DS (V)")
    ax.set_ylabel("I_D (mA)")
    ax.set_title("DC Drain Load Line + Q-point")
    ax.grid(True, alpha=0.3)
    ax.set_xlim(left=min(-0.5, res.vdsq - 1), right=max(inp.vdd * 1.05, res.vdsq * 1.1, 1))
    ax.set_ylim(bottom=min(-0.5, -id_sat * 0.05), top=max(id_sat, res.idq) * 1.25)
    ax.legend(fontsize=7.5, loc="best")
    fig.tight_layout()
    return _fig_to_base64(fig)
