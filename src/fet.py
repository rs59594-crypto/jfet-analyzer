"""DC bias solver for N-channel JFET / d-MOSFET / e-MOSFET (units: mA, kΩ, V)."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


DEVICES = ("jfet", "dmos", "emos")
BIASES = ("fixed", "self", "voltage_divider", "drain_feedback")
DEVICE_LABEL = {"jfet": "JFET (N-channel)", "dmos": "d-MOSFET (N-channel)", "emos": "e-MOSFET (N-channel)"}
BIAS_LABEL = {
    "fixed": "Fixed Bias",
    "self": "Self-Bias",
    "voltage_divider": "Voltage-Divider Bias",
    "drain_feedback": "Drain-to-Gate Feedback Bias",
}

# Supported (device, bias) combinations per Lab 06 EE01-EE09.
SUPPORTED = {
    ("jfet", "fixed"),
    ("jfet", "self"),
    ("jfet", "voltage_divider"),
    ("dmos", "fixed"),
    ("dmos", "self"),
    ("dmos", "voltage_divider"),
    ("emos", "fixed"),
    ("emos", "voltage_divider"),
    ("emos", "drain_feedback"),
}


@dataclass(frozen=True)
class Inputs:
    device: str
    bias: str
    vdd: float
    rd: float
    rs: float
    r1: float
    r2: float
    rg: float
    vg: float  # external gate voltage for fixed bias (V)
    idss: float  # mA
    vp: float  # V (negative for JFET/d-MOSFET)
    vt: float  # V (positive for e-MOSFET)
    k: float  # mA/V^2


@dataclass(frozen=True)
class Result:
    device: str
    bias: str
    idq: float
    vgsq: float
    vdsq: float
    vg_node: float
    vs_node: float
    vd_node: float
    status: str
    note: str
    equation: str
    bias_equation: str
    region_check: str


def _pos(value: float, name: str) -> float:
    if not isfinite(value) or value <= 0:
        raise ValueError(f"{name} ต้องมากกว่า 0 (ได้ {value:g})")
    return value


def _nonneg(value: float, name: str) -> float:
    if not isfinite(value) or value < 0:
        raise ValueError(f"{name} ต้องไม่ติดลบ (ได้ {value:g})")
    return value


def _finite(value: float, name: str) -> float:
    if not isfinite(value):
        raise ValueError(f"{name} ไม่ถูกต้อง")
    return value


def device_current(device: str, idss: float, vp: float, vt: float, k: float, vgs: float) -> float:
    """Return I_D (mA) from transfer equation, or raise ValueError if out of model scope."""
    if device in ("jfet", "dmos"):
        _pos(idss, "I_DSS")
        if not isfinite(vp) or vp >= 0:
            raise ValueError("V_P (V_GS(off)) ต้องเป็นค่าลบสำหรับ JFET/d-MOSFET")
        if device == "jfet" and vgs > 0:
            raise ValueError("JFET N-channel: V_GS > 0 ไม่อยู่ในขอบเขต (reverse-biased gate)")
        if vgs <= vp:
            return 0.0
        return idss * (1.0 - vgs / vp) ** 2
    if device == "emos":
        _pos(k, "K")
        _finite(vt, "V_T")
        if vgs <= vt:
            return 0.0
        return k * (vgs - vt) ** 2
    raise ValueError("ชนิดอุปกรณ์ไม่รองรับ")


def transfer_samples(device: str, idss: float, vp: float, vt: float, k: float, n: int = 160) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    if device in ("jfet", "dmos"):
        _pos(idss, "I_DSS")
        if vp >= 0:
            raise ValueError("V_P ต้องเป็นค่าลบ")
        v_max = 0.0 if device == "jfet" else max(abs(vp) * 0.8, 2.0)
        # include a little below VP for cutoff visibility
        v_min = vp * 1.2
        for i in range(n):
            vgs = v_min + (v_max - v_min) * i / (n - 1)
            points.append((vgs, device_current(device, idss, vp, vt, k, vgs)))
    else:
        _pos(k, "K")
        v_min = min(0.0, vt - 1.0)
        # choose a display range that reaches a reasonable current
        id_target = max(idss, 10.0) if idss > 0 else 10.0
        v_max = vt + (id_target / k) ** 0.5
        v_max = max(v_max, vt + 3.0)
        for i in range(n):
            vgs = v_min + (v_max - v_min) * i / (n - 1)
            points.append((vgs, device_current(device, idss, vp, vt, k, vgs)))
    return points


def _solve_bisection(func, lo: float, hi: float, tol: float = 1e-9, max_iter: int = 300) -> float | None:
    flo, fhi = func(lo), func(hi)
    if flo == 0:
        return lo
    if fhi == 0:
        return hi
    if flo * fhi > 0:
        return None
    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        fmid = func(mid)
        if abs(fmid) < tol or (hi - lo) / 2.0 < tol:
            return mid
        if flo * fmid < 0:
            hi, fhi = mid, fmid
        else:
            lo, flo = mid, fmid
    return (lo + hi) / 2.0


def _vg_node(inp: Inputs) -> float:
    if inp.bias == "fixed":
        return _finite(inp.vg, "V_G (Gate bias)")
    if inp.bias == "self":
        return 0.0
    if inp.bias in ("voltage_divider",):
        _pos(inp.r1, "R1")
        _pos(inp.r2, "R2")
        return inp.vdd * inp.r2 / (inp.r1 + inp.r2)
    if inp.bias == "drain_feedback":
        # VG follows VD; handled in solver via equation, but for node reporting we return VD after solve.
        return 0.0
    raise ValueError("bias ไม่รองรับ")


def _bias_id(vgs: float, inp: Inputs, vg: float) -> float:
    """I_D implied by bias circuit (mA) for a candidate VGS."""
    if inp.bias == "fixed":
        # VGS fixed by source/gate; bias line is vertical in transfer plane (handled separately)
        return float("nan")
    if inp.bias in ("self", "voltage_divider"):
        if inp.rs <= 0:
            return float("nan")
        # VGS = VG - ID*RS => ID = (VG - VGS)/RS
        return (vg - vgs) / inp.rs
    if inp.bias == "drain_feedback":
        # VGS = VDD - ID*RD (source grounded, IG~0) => ID = (VDD - VGS)/RD
        _pos(inp.rd, "R_D")
        return (inp.vdd - vgs) / inp.rd
    return float("nan")


def solve(inp: Inputs) -> Result:
    if (inp.device, inp.bias) not in SUPPORTED:
        raise ValueError(f"ยังไม่รองรับคู่ device/bias นี้: {inp.device} / {inp.bias}")

    _pos(inp.vdd, "V_DD")
    _nonneg(inp.rd, "R_D")
    _nonneg(inp.rs, "R_S")
    if inp.rd == 0 and inp.bias != "fixed":
        # RD=0 unusual, but keep general; VDD still needed. allow 0 only for fixed? better require >0 for cases with drain resistor effect.
        pass
    # require RD > 0 generally
    _pos(inp.rd, "R_D")

    if inp.device in ("jfet", "dmos"):
        _pos(inp.idss, "I_DSS")
        if inp.vp >= 0:
            raise ValueError("V_P (V_GS(off)) ต้องเป็นค่าลบ")
        device_eq = f"I_D = I_DSS(1 - V_GS/V_P)^2 = {inp.idss:g}(1 - V_GS/{inp.vp:g})^2 mA"
    else:
        _pos(inp.k, "K")
        if not isfinite(inp.vt):
            raise ValueError("V_T ไม่ถูกต้อง")
        device_eq = f"I_D = K(V_GS - V_T)^2 = {inp.k:g}(V_GS - {inp.vt:g})^2 mA"

    vg = _vg_node(inp)

    # Determine search range for VGS
    if inp.device in ("jfet", "dmos"):
        vgs_lo = inp.vp
        vgs_hi = 0.0 if inp.device == "jfet" else max(abs(inp.vp) * 1.5, inp.vdd, 5.0)
    else:
        vgs_lo = min(0.0, inp.vt - 2.0)
        vgs_hi = max(inp.vdd, inp.vt + 10.0)

    status = "VALID"
    note_parts: list[str] = []
    vgsq: float | None = None
    idq: float | None = None
    cutoff = False

    if inp.bias == "fixed":
        vgsq = vg - 0.0  # source grounded
        if inp.device == "jfet" and vgsq > 0:
            raise ValueError("JFET Fixed Bias: V_GS > 0 ไม่อยู่ในขอบเขต (reverse-biased gate)")
        if inp.device == "emos" and vgsq <= inp.vt:
            cutoff = True
            idq = 0.0
        elif inp.device in ("jfet", "dmos") and vgsq <= inp.vp:
            cutoff = True
            idq = 0.0
        else:
            idq = device_current(inp.device, inp.idss, inp.vp, inp.vt, inp.k, vgsq)
        bias_eq = f"Fixed Bias: V_G = {vg:g} V, V_S = 0 V => V_GS = V_G - V_S = {vgsq:g} V"
    else:
        # Solve f(VGS)=ID_device(VGS)-ID_bias(VGS)=0
        def f(vgs: float) -> float:
            id_dev = device_current(inp.device, inp.idss, inp.vp, inp.vt, inp.k, vgs)
            id_b = _bias_id(vgs, inp, vg)
            return id_dev - id_b

        if inp.bias in ("self", "voltage_divider"):
            _pos(inp.rs, "R_S")
            if inp.bias == "voltage_divider":
                bias_eq = (
                    f"Voltage Divider: V_G = V_DD*R2/(R1+R2) = {vg:.4g} V, "
                    f"V_GS = V_G - I_D*R_S = {vg:.4g} - I_D*{inp.rs:g}"
                )
            else:
                bias_eq = f"Self-Bias: V_G = 0 V, V_GS = -I_D*R_S = -I_D*{inp.rs:g}"
            # For JFET/dMOS self-like, search [VP,0] (and allow positive for dmos divider? rare)
            lo, hi = vgs_lo, vgs_hi
            # constrain to physically sensible region for device
            if inp.device == "jfet":
                lo, hi = inp.vp, 0.0
            elif inp.device == "dmos":
                lo, hi = inp.vp, max(vg, abs(inp.vp) * 1.5, inp.vdd)
            else:  # emos
                lo, hi = min(0.0, inp.vt - 1.0), max(vg, inp.vt + 10.0)
            root = _solve_bisection(f, lo, hi)
            if root is None:
                # maybe cutoff for emos (VG <= VT gives no conduction)
                if inp.device == "emos" and vg <= inp.vt:
                    vgsq, idq, cutoff = vg, 0.0, True
                else:
                    # scan for sign change
                    root = _scan_root(f, lo, hi)
            if vgsq is None:
                if root is None:
                    raise ValueError("ไม่พบ physical root ที่อยู่ในช่วงโมเดล (ตรวจค่าพารามิเตอร์/ช่วงการทำงาน)")
                vgsq = root
                idq = device_current(inp.device, inp.idss, inp.vp, inp.vt, inp.k, vgsq)
        elif inp.bias == "drain_feedback":
            bias_eq = f"Drain-Feedback: V_GS ≈ V_D = V_DD - I_D*R_D = {inp.vdd:g} - I_D*{inp.rd:g} (I_G≈0)"
            if inp.device == "emos":
                lo, hi = min(0.0, inp.vt - 1.0), inp.vdd
            else:
                lo, hi = inp.vp, inp.vdd
            root = _solve_bisection(f, lo, hi)
            if root is None:
                if inp.device == "emos" and inp.vdd <= inp.vt:
                    vgsq, idq, cutoff = inp.vdd, 0.0, True
                else:
                    root = _scan_root(f, lo, hi)
            if vgsq is None:
                if root is None:
                    raise ValueError("ไม่พบ physical root สำหรับ Drain-Feedback (ตรวจพารามิเตอร์)")
                vgsq = root
                idq = device_current(inp.device, inp.idss, inp.vp, inp.vt, inp.k, vgsq)
        else:
            raise ValueError("bias ไม่รองรับ")

    assert vgsq is not None and idq is not None

    # Node voltages
    if inp.bias == "drain_feedback":
        vs = 0.0
        vd = inp.vdd - idq * inp.rd
        vg_node = vd  # gate tied to drain
        vgsq = vg_node - vs
    else:
        vs = idq * inp.rs
        vd = inp.vdd - idq * inp.rd
        vg_node = vg

    vdsq = vd - vs

    # Region / validity checks
    if cutoff or idq <= 1e-9:
        status = "CUTOFF"
        note_parts.append("อุปกรณ์อยู่ในภาวะ Cutoff (I_D ≈ 0)")
        region_check = "Cutoff: ไม่เข้าเงื่อนไขนำกระแสของโมเดล"
    else:
        if inp.device in ("jfet", "dmos"):
            boundary = vgsq - inp.vp  # VDS >= VGS - VP
            region_check = f"ต้องมี V_DS >= V_GS - V_P => {vdsq:.4g} >= {boundary:.4g} V"
            if vdsq < boundary - 1e-9:
                status = "WARNING: region not satisfied"
                note_parts.append("V_DS ต่ำกว่าเงื่อนไข saturation ของ Shockley model (ผล Q ไม่รับรอง)")
            else:
                note_parts.append("ผ่านเงื่อนไข Shockley saturation")
            if inp.device == "jfet" and vgsq > 1e-9:
                status = "WARNING: invalid JFET bias"
                note_parts.append("JFET N-channel ไม่ควรมี V_GS > 0")
        else:
            boundary = vgsq - inp.vt
            region_check = f"ต้องมี V_DS >= V_GS - V_T => {vdsq:.4g} >= {boundary:.4g} V"
            if vgsq <= inp.vt + 1e-9:
                status = "CUTOFF"
                note_parts.append("V_GS <= V_T: Cutoff")
            elif vdsq < boundary - 1e-9:
                status = "WARNING: region not satisfied"
                note_parts.append("V_DS ต่ำกว่าเงื่อนไข saturation ของ square-law model (อาจอยู่ใน triode)")
            else:
                note_parts.append("ผ่านเงื่อนไข saturation (square-law)")

    if vdsq < -1e-9:
        status = "WARNING: invalid result"
        note_parts.append("V_DS เป็นลบ — ตรวจค่าพารามิเตอร์/โหลด")

    note = " | ".join(note_parts) if note_parts else "OK"
    return Result(
        device=inp.device,
        bias=inp.bias,
        idq=idq,
        vgsq=vgsq,
        vdsq=vdsq,
        vg_node=vg_node,
        vs_node=vs,
        vd_node=vd,
        status=status,
        note=note,
        equation=device_eq,
        bias_equation=bias_eq,
        region_check=region_check,
    )


def _scan_root(func, lo: float, hi: float, steps: int = 2000) -> float | None:
    prev_x = lo
    prev_f = func(prev_x)
    for i in range(1, steps + 1):
        x = lo + (hi - lo) * i / steps
        fx = func(x)
        if prev_f == 0:
            return prev_x
        if prev_f * fx <= 0:
            r = _solve_bisection(func, prev_x, x)
            return r if r is not None else x
        prev_x, prev_f = x, fx
    return None
