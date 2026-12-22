"""Engineering checks for the Lab 06 Web UI (standard library unittest)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import create_app
from presets import CASES, as_form


class Lab06WebTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = create_app().test_client()

    def test_all_ee_cases_render_q_and_graphs(self) -> None:
        for case in CASES:
            with self.subTest(case=case.code):
                res = self.client.post("/", data=as_form(case))
                html = res.get_data(as_text=True)
                self.assertEqual(res.status_code, 200)
                self.assertIn("I_DQ", html)
                self.assertIn("Transfer Characteristic", html)
                self.assertIn("DC Drain Load Line", html)
                self.assertNotIn("notice warn", html)

    def test_reference_values(self) -> None:
        by_code = {c.code: c for c in CASES}
        checks = {
            "EE02": "2.0000 mA",
            "EE04": "12.5000 mA",
            "EE07": "4.0000 mA",
            "EE09": "4.0000 mA",
        }
        for code, expected in checks.items():
            html = self.client.post("/", data=as_form(by_code[code])).get_data(as_text=True)
            self.assertIn(expected, html, code)

    def test_cutoff_and_region_warning_and_sensitivity(self) -> None:
        by_code = {c.code: c for c in CASES}
        low_vg = as_form(by_code["EE07"])
        low_vg["vg"] = "1"
        self.assertIn("CUTOFF", self.client.post("/", data=low_vg).get_data(as_text=True))

        low_vdd = as_form(by_code["EE02"])
        low_vdd["vdd"] = "6"
        self.assertIn("WARNING: region not satisfied",
                      self.client.post("/", data=low_vdd).get_data(as_text=True))

        bad_rs = as_form(by_code["EE02"])
        bad_rs["rs"] = "0"
        self.assertIn("notice warn", self.client.post("/", data=bad_rs).get_data(as_text=True))

        rs2 = as_form(by_code["EE02"])
        rs2["rs"] = "2"
        html = self.client.post("/", data=rs2).get_data(as_text=True)
        self.assertIn("1.2192 mA", html)


if __name__ == "__main__":
    unittest.main()
