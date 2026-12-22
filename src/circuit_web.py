"""Inline SVG schematic for each FET device / bias combination (presentational only)."""

from __future__ import annotations

from html import escape

from fet import Inputs


def _fmt(v: float) -> str:
    return f"{v:g}"


def schematic_svg(inp: Inputs) -> str:
    """Return an SVG string showing the selected bias topology with current values."""
    gate_line = ""
    if inp.bias == "fixed":
        gate_line = f"""
        <path d="M180 220 V315" stroke="#395f75" stroke-width="2.4" fill="none"/>
        <circle cx="180" cy="325" r="12" fill="#fff" stroke="#395f75" stroke-width="2"/>
        <text x="180" y="329" text-anchor="middle" font-size="12" fill="#395f75">+</text>
        <path d="M180 337 V365 H330" stroke="#395f75" stroke-width="2.4" fill="none"/>
        <text x="105" y="328" font-size="14" fill="#254d67">V_G = {_fmt(inp.vg)} V</text>
        """
    elif inp.bias == "self":
        gate_line = """
        <path d="M180 220 V350 H330" stroke="#395f75" stroke-width="2.4" fill="none"/>
        <text x="92" y="295" font-size="14" fill="#254d67">V_G = 0 V</text>
        """
    elif inp.bias == "voltage_divider":
        gate_line = f"""
        <path d="M180 220 V242" stroke="#395f75" stroke-width="2.4" fill="none"/>
        <rect x="169" y="242" width="22" height="54" fill="#fff" stroke="#395f75" stroke-width="2.4"/>
        <path d="M180 296 V320" stroke="#395f75" stroke-width="2.4" fill="none"/>
        <rect x="169" y="320" width="22" height="54" fill="#fff" stroke="#395f75" stroke-width="2.4"/>
        <path d="M180 374 V400 H330" stroke="#395f75" stroke-width="2.4" fill="none"/>
        <text x="86" y="272" font-size="14" fill="#254d67">R1 = {_fmt(inp.r1)} kΩ</text>
        <text x="86" y="350" font-size="14" fill="#254d67">R2 = {_fmt(inp.r2)} kΩ</text>
        """
    elif inp.bias == "drain_feedback":
        gate_line = f"""
        <path d="M180 220 V150 H330" stroke="#395f75" stroke-width="2.4" fill="none"/>
        <rect x="169" y="164" width="22" height="48" fill="#fff" stroke="#395f75" stroke-width="2.4"/>
        <text x="86" y="192" font-size="14" fill="#254d67">R_G (Gate←Drain)</text>
        """

    # N-channel arrow points into channel for JFET; d/e MOSFET shows insulated gate (gap)
    if inp.device == "jfet":
        symbol = '<path d="M330 200 V310" stroke="#395f75" stroke-width="4"/><path d="M180 220 H330"/><path d="M305 211 L330 220 L305 229 Z" fill="#395f75"/>'
    else:
        symbol = (
            '<path d="M330 200 V310" stroke="#395f75" stroke-width="4"/>'
            '<path d="M180 220 H312" stroke="#395f75" stroke-width="2.4"/>'
            '<path d="M318 204 V236" stroke="#395f75" stroke-width="3"/>'
            '<path d="M330 204 V236" stroke="#395f75" stroke-width="3"/>'
        )

    return f"""<svg viewBox="0 0 470 430" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Schematic">
<rect width="470" height="430" fill="#f7fafc"/>
<text x="18" y="30" font-size="15" font-weight="700" fill="#103658">{escape(inp.device.upper())} · {escape(inp.bias.replace('_',' '))}</text>
<g stroke="#395f75" stroke-width="2.4" fill="none">
  <path d="M330 60 V100"/>
  <rect x="319" y="100" width="22" height="60" fill="#fff"/>
  <path d="M330 160 V200"/>
  <path d="M330 310 V326"/>
  <rect x="319" y="326" width="22" height="56" fill="#fff"/>
  <path d="M330 382 V405"/>
</g>
{gate_line}
{symbol}
<g fill="#254d67" font-size="14">
  <text x="330" y="50" text-anchor="middle" font-weight="700">+V_DD = {_fmt(inp.vdd)} V</text>
  <text x="355" y="135">R_D = {_fmt(inp.rd)} kΩ</text>
  <text x="355" y="360">R_S = {_fmt(inp.rs)} kΩ</text>
  <text x="352" y="216">D</text>
  <text x="352" y="300">S</text>
  <text x="148" y="214">G</text>
  <text x="330" y="422" text-anchor="middle">GND</text>
</g>
</svg>"""
