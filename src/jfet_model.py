"""N-channel JFET DC transfer model (Shockley), units: mA, V, kΩ."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TransferPoint:
    vgs: float  # V
    id: float  # mA
    region: str  # "shockley" | "cutoff"


def _require_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than 0 (got {value})")


def _require_negative(value: float, name: str) -> None:
    if value >= 0:
        raise ValueError(f"{name} must be negative for N-channel JFET (got {value})")


def drain_current(idss: float, vp: float, vgs: float) -> TransferPoint:
    """Return I_D given IDSS (mA), VP (V, <0) and VGS (V)."""
    _require_positive(idss, "IDSS")
    _require_negative(vp, "VP")
    if vgs > 0:
        raise ValueError("VGS > 0 is outside this lab's model scope")
    if vgs <= vp:
        return TransferPoint(vgs=vgs, id=0.0, region="cutoff")
    return TransferPoint(vgs=vgs, id=idss * (1.0 - vgs / vp) ** 2, region="shockley")


def transfer_curve(idss: float, vp: float, steps: int = 101) -> list[TransferPoint]:
    """Sample VGS from VP to 0 V inclusive (Shockley valid range)."""
    _require_positive(idss, "IDSS")
    _require_negative(vp, "VP")
    if steps < 2:
        raise ValueError("steps must be at least 2")
    return [
        drain_current(idss, vp, vp + (0.0 - vp) * i / (steps - 1))
        for i in range(steps)
    ]
