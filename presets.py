"""Reference input sets for Lab 06 EE01-EE09 (units: V, kΩ, mA, mA/V²)."""

from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Case:
    code: str
    title: str
    device: str
    bias: str
    vdd: float
    rd: float
    rs: float
    r1: float
    r2: float
    rg: float
    vg: float
    idss: float
    vp: float
    vt: float
    k: float
    check: str


CASES: tuple[Case, ...] = (
    Case("EE01", "JFET Fixed Bias", "jfet", "fixed", 15, 2, 0, 0, 0, 1000, -2, 8, -4, 0, 0,
         "V_GS = V_G; ใช้ V_G ลบเพื่อไม่ให้ gate forward-bias"),
    Case("EE02", "JFET Self-Bias", "jfet", "self", 15, 2, 1, 0, 0, 1000, 0, 8, -4, 0, 0,
         "Shockley ตัด Bias Line; Q = (−2 V, 2 mA)"),
    Case("EE03", "JFET Voltage Divider", "jfet", "voltage_divider", 15, 1, 1, 400, 100, 1000, 0, 8, -4, 0, 0,
         "V_G=3 V แต่ V_GS ติดลบจาก I_D·R_S; เลือก physical root"),
    Case("EE04", "d-MOSFET Fixed Bias", "dmos", "fixed", 15, 0.5, 0, 0, 0, 1000, 1, 8, -4, 0, 0,
         "d-MOSFET ทำงานได้ที่ V_GS > 0 ภายใต้ Shockley"),
    Case("EE05", "d-MOSFET Self-Bias", "dmos", "self", 15, 0.5, 1, 0, 0, 1000, 0, 8, -4, 0, 0,
         "V_G=0 และ R_S feedback กำหนด V_GS = −I_D·R_S"),
    Case("EE06", "d-MOSFET Voltage Divider", "dmos", "voltage_divider", 15, 0.5, 0.2, 400, 100, 1000, 0, 8, -4, 0, 0,
         "V_G จาก divider ร่วมกับ V_S = I_D·R_S"),
    Case("EE07", "e-MOSFET Fixed Bias", "emos", "fixed", 15, 2, 0, 0, 0, 1000, 4, 0, 0, 2, 1,
         "Square-law; ลด V_G ต่ำกว่า V_T จะเป็น Cutoff"),
    Case("EE08", "e-MOSFET Voltage Divider", "emos", "voltage_divider", 15, 2, 0.5, 200, 100, 1000, 0, 0, 0, 2, 0.5,
         "V_G = 5 V สูงกว่า V_T; V_GS = V_G − I_D·R_S"),
    Case("EE09", "e-MOSFET Drain Feedback", "emos", "drain_feedback", 12, 2, 0, 0, 0, 1000, 0, 0, 0, 2, 1,
         "Gate ต่อ Drain ผ่าน R_G: V_GS ≈ V_D = V_DD − I_D·R_D"),
)

CASE_BY_CODE = {c.code: c for c in CASES}


def as_form(case: Case) -> dict[str, str]:
    d = asdict(case)
    return {k: str(v) for k, v in d.items()}
