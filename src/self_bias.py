"""N-channel JFET DC self-bias solver (units: mA, kΩ, V)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class QPoint:
    idq: float  # mA
    vgsq: float  # V
    vdsq: float  # V
    status: str  # "VALID" | "WARNING: model not applicable"
    note: str


def _require_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than 0 (got {value})")


def _require_negative(value: float, name: str) -> None:
    if value >= 0:
        raise ValueError(f"{name} must be negative for N-channel JFET (got {value})")


def _net(vgs: float, idss: float, vp: float, rs: float) -> float:
    """g(VGS) = I_D(Shockley) + VGS/RS; root means Shockley == -VGS/RS."""
    return idss * (1.0 - vgs / vp) ** 2 + vgs / rs


def solve_self_bias(
    idss: float,
    vp: float,
    vdd: float,
    rd: float,
    rs: float,
    tol: float = 1e-10,
    max_iter: int = 200,
) -> QPoint:
    """Find the physical root V_P <= V_GS <= 0 by bisection, then check region."""
    _require_positive(idss, "IDSS")
    _require_negative(vp, "VP")
    _require_positive(vdd, "VDD")
    _require_positive(rd, "RD")
    _require_positive(rs, "RS")

    lo, hi = vp, 0.0  # g(VP) = VP/RS < 0, g(0) = IDSS > 0
    flo, fhi = _net(lo, idss, vp, rs), _net(hi, idss, vp, rs)
    if not (flo < 0 < fhi):
        raise ValueError("No bracketed physical root in V_P <= V_GS <= 0")

    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        fmid = _net(mid, idss, vp, rs)
        if abs(fmid) < tol or (hi - lo) / 2.0 < tol:
            lo = hi = mid
            break
        if fmid < 0:
            lo, flo = mid, fmid
        else:
            hi, fhi = mid, fmid

    vgsq = (lo + hi) / 2.0
    idq = -vgsq / rs  # mA, since V / kΩ = mA
    vdsq = vdd - idq * (rd + rs)  # V
    required = vgsq - vp  # saturation boundary for N-channel (V)

    if vdsq >= required - 1e-9:
        note = f"V_DSQ={vdsq:.4f} V >= V_GSQ-V_P={required:.4f} V (saturation model OK)"
        return QPoint(idq, vgsq, vdsq, "VALID", note)

    note = (
        f"V_DSQ={vdsq:.4f} V < V_GSQ-V_P={required:.4f} V; "
        "Shockley saturation assumption fails. Model not applicable."
    )
    return QPoint(idq, vgsq, vdsq, "WARNING: model not applicable", note)
