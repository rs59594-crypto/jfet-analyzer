"""CLI entry point for the JFET analyzer.

Units are mA / kΩ / V throughout. Run from project root:
  python src/main.py --idss 8 --vp -4 --output outputs/transfer_curve.png
  python src/main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
"""

from __future__ import annotations

import argparse
import sys

from circuit import draw_circuit
from jfet_model import drain_current, transfer_curve
from plot_transfer import plot_transfer
from self_bias import solve_self_bias


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="JFET transfer + self-bias (mA/kΩ/V)")
    parser.add_argument("--idss", type=float, required=True, help="I_DSS in mA (>0)")
    parser.add_argument("--vp", type=float, required=True, help="V_P in V (<0)")
    parser.add_argument("--vgs", type=float, help="single V_GS in V to evaluate (transfer only)")
    parser.add_argument("--vdd", type=float, help="V_DD in V (>0) for self-bias")
    parser.add_argument("--rd", type=float, help="R_D in kΩ (>0) for self-bias")
    parser.add_argument("--rs", type=float, help="R_S in kΩ (>0) for self-bias")
    parser.add_argument("--output", default="outputs/transfer_curve.png")
    args = parser.parse_args(argv)

    bias_args = [args.vdd, args.rd, args.rs]
    if any(v is not None for v in bias_args) and not all(v is not None for v in bias_args):
        print("ERROR: --vdd, --rd and --rs must be supplied together", file=sys.stderr)
        return 1

    try:
        if all(v is not None for v in bias_args):
            q = solve_self_bias(args.idss, args.vp, args.vdd, args.rd, args.rs)
            print(f"I_DQ = {q.idq:.4f} mA")
            print(f"V_GSQ = {q.vgsq:.4f} V  (check: -I_DQ*R_S = {-q.idq * args.rs:.4f} V)")
            print(f"V_DSQ = {q.vdsq:.4f} V")
            print(f"Status: {q.status}")
            print(f"Note: {q.note}")
            curve = "outputs/self_bias_analysis.png"
            plot_transfer(args.idss, args.vp, curve, args.rs, (q.vgsq, q.idq))
            print(f"Plot saved: {curve}")
            circuit = "outputs/circuit.png"
            draw_circuit(args.vdd, args.rd, args.rs, circuit)
            print(f"Circuit saved: {circuit}")
        elif args.vgs is not None:
            p = drain_current(args.idss, args.vp, args.vgs)
            print(f"V_GS = {p.vgs:g} V -> I_D = {p.id:.4f} mA ({p.region})")
            print(f"Plot saved: {plot_transfer(args.idss, args.vp, args.output)}")
        else:
            points = transfer_curve(args.idss, args.vp)
            print(f"Transfer samples: {len(points)} points from V_P={args.vp:g} V to 0 V")
            print(f"V_GS=0 -> I_D={points[-1].id:g} mA; V_GS=V_P -> I_D={points[0].id:g} mA")
            print(f"Plot saved: {plot_transfer(args.idss, args.vp, args.output)}")
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
