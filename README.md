# jfet-analyzer

ต่อยอดเป็น **Lab 06 (ENG29 2121) — FET Bias & Q-Point Analyzer** (Web UI ด้วย Flask)
รองรับ N-channel **JFET / d-MOSFET / e-MOSFET** ครบ 9 กรณี **EE01–EE09** (Fixed, Self, Voltage-Divider, Drain-to-Gate Feedback) พร้อม Transfer×Bias Intersection, DC Drain Load Line, Node Voltages และ Operating Status/Warning

## วิธีเปิดระบบ Lab 06 (Web)

```powershell
python -m pip install -r requirements.txt
python -m flask --app app run --debug
```

เปิด `http://127.0.0.1:5000` → เลือกกรณี EE01–EE09 หรือเปลี่ยนพารามิเตอร์แล้วกด **คำนวณ Q-point**
รายละเอียดการตรวจผล: `docs/lab06_validation.md`

---

## Lab 05 (ต้นทาง) — JFET CLI

โปรเจกต์ Lab 05 (ENG29 2121) — วิเคราะห์ **N-channel JFET** แบบ DC:

- **Transfer characteristic** ตามสมการ Shockley `I_D = I_DSS(1 − V_GS/V_P)²` (`V_P < 0`)
- **Self-bias Q-point** จากการตัดกันของ Shockley กับ `V_GS = −I_D·R_S`
- ตรวจ **physical root** (`V_P ≤ V_GS ≤ 0`) และเงื่อนไข saturation `V_DS ≥ V_GS − V_P`
- แสดง `VALID` หรือ `WARNING: model not applicable` เมื่อแบบจำลองใช้ไม่ได้

**หน่วยที่ใช้ทั้งระบบ: mA / kΩ / V** (ห้ามผสม A/Ω)

## ติดตั้ง

ต้องการ Python 3.10+ (ในเครื่องผู้เขียนใช้ 3.15.2) และ `matplotlib`:

```powershell
python -m pip install matplotlib
```

ไม่ใช้ Flask, ngspice, SPICE, Playwright หรือ dependency อื่นนอกจาก `matplotlib`

## วิธีรัน

รันจาก root ของโปรเจกต์ (`jfet-analyzer`):

```powershell
# Transfer curve อย่างเดียว (Step 5)
python src/main.py --idss 8 --vp -4 --output outputs/transfer_curve.png

# ค่าเดียว V_GS
python src/main.py --idss 8 --vp -4 --vgs -2

# Self-bias (Step 6)
python src/main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1

# กรณี VDD ต่ำ → ต้องเห็น WARNING
python src/main.py --idss 8 --vp -4 --vdd 6 --rd 2 --rs 1
```

Arguments:

| Option | ความหมาย | หน่วย/เงื่อนไข |
|---|---|---|
| `--idss` | `I_DSS` | mA, > 0 |
| `--vp` | `V_P = V_GS(off)` | V, < 0 (N-channel) |
| `--vgs` | ค่า `V_GS` เดี่ยว ๆ (transfer) | V, `V_P ≤ V_GS ≤ 0` |
| `--vdd` | แหล่งจ่าย | V, > 0 |
| `--rd`, `--rs` | ตัวต้านทาน drain/source | kΩ, > 0 (ต้องส่งคู่กับ `--vdd`) |
| `--output` | ไฟล์กราฟ transfer | default `outputs/transfer_curve.png` |

## ตัวอย่าง Output (รันจริง)

```text
$ python src/main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
I_DQ = 2.0000 mA
V_GSQ = -2.0000 V  (check: -I_DQ*R_S = -2.0000 V)
V_DSQ = 9.0000 V
Status: VALID
Note: V_DSQ=9.0000 V >= V_GSQ-V_P=2.0000 V (saturation model OK)
Plot saved: outputs/self_bias_analysis.png
Circuit saved: outputs/circuit.png

$ python src/main.py --idss 8 --vp -4 --vdd 6 --rd 2 --rs 1
V_DSQ = 0.0000 V
Status: WARNING: model not applicable
```

## โครงสร้างไฟล์

```text
jfet-analyzer/
├── README.md
├── .gitignore
├── src/
│   ├── jfet_model.py     # transfer current + curve samples
│   ├── self_bias.py      # physical root, Q-point, region status (bisection)
│   ├── plot_transfer.py  # plot + load line + Q marker
│   ├── circuit.py        # circuit diagram with labels from input
│   └── main.py           # CLI
├── docs/
│   ├── ideas.md          # Before AI + AI Review
│   ├── design.md         # requirements, contract, architecture diagram
│   └── validation.md     # 7 test cases + hand calculation
└── outputs/
    ├── transfer_curve.png       # Step 5 transfer plot
    ├── self_bias_analysis.png   # transfer + self-bias load line + Q
    └── circuit.png              # labelled JFET self-bias circuit
```

## เอกสารประกอบ

- `docs/ideas.md` — ไอเดียก่อน AI และการทบทวนโดย AI
- `docs/design.md` — FR/NFR/Acceptance Criteria/Input–Output Contract/Architecture
- `docs/validation.md` — ผลรันจริงเทียบสมการ รวมกรณี warning

 ข้อจำกัด: แบบจำลอง DC อุดมคติสำหรับการสอนเท่านั้น ใช้ได้เฉพาะช่วงที่ระบุไว้ใน `docs/design.md`; กรณี `V_DS < V_GS − V_P` จะแสดง warning แทนการอ้างผลว่าเป็น Q-point ที่เชื่อถือได้
