"""Flask Web UI for Lab 06 — FET Bias & Q-Point Analyzer."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from flask import Flask, render_template, request

from circuit_web import schematic_svg
from fet import BIAS_LABEL, DEVICE_LABEL, Inputs, Result, solve
from plotting import plot_load_line, plot_transfer_bias
from presets import CASES, CASE_BY_CODE, as_form


def _parse_number(form, key: str, label: str) -> float:
    raw = form.get(key, "").strip()
    if raw == "":
        return 0.0
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"{label} ต้องเป็นตัวเลข (ได้ '{raw}')") from exc


def _build_inputs(form) -> Inputs:
    return Inputs(
        device=form.get("device", "jfet"),
        bias=form.get("bias", "self"),
        vdd=_parse_number(form, "vdd", "V_DD"),
        rd=_parse_number(form, "rd", "R_D"),
        rs=_parse_number(form, "rs", "R_S"),
        r1=_parse_number(form, "r1", "R1"),
        r2=_parse_number(form, "r2", "R2"),
        rg=_parse_number(form, "rg", "R_G"),
        vg=_parse_number(form, "vg", "V_G"),
        idss=_parse_number(form, "idss", "I_DSS"),
        vp=_parse_number(form, "vp", "V_P"),
        vt=_parse_number(form, "vt", "V_T"),
        k=_parse_number(form, "k", "K"),
    )


def create_app() -> Flask:
    app = Flask(__name__)

    @app.route("/", methods=["GET", "POST"])
    def index():
        selected = request.form.get("case", request.args.get("case", "EE02"))
        if selected not in CASE_BY_CODE:
            selected = "EE02"
        values = as_form(CASE_BY_CODE[selected]) if request.method == "GET" else dict(request.form)
        error = None
        result: Result | None = None
        inputs: Inputs | None = None

        if request.method == "POST":
            try:
                inputs = _build_inputs(request.form)
                result = solve(inputs)
            except ValueError as exc:
                error = str(exc)

        return render_template(
            "index.html",
            cases=CASES,
            selected=selected,
            case_check=CASE_BY_CODE[selected].check,
            values=values,
            error=error,
            result=result,
            inputs=inputs,
            schematic=schematic_svg(inputs) if inputs is not None else "",
            plot_transfer=plot_transfer_bias(inputs, result) if result else "",
            plot_load=plot_load_line(inputs, result) if result else "",
            device_label=DEVICE_LABEL,
            bias_label=BIAS_LABEL,
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
