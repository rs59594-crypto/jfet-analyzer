# Validation — jfet-analyzer (Lab 05)

หน่วยที่ใช้ทุกกรณี: `I_DSS` mA, `V_P/V_GS/V_DD/V_DS` V, `R_D/R_S` kΩ, `I_D` mA

## ผลรันจริง (copy จาก Terminal)

```text
$ python src/main.py --idss 8 --vp -4 --vgs 0 --output outputs/check_vgs0.png
V_GS = 0 V -> I_D = 8.0000 mA (shockley)

$ python src/main.py --idss 8 --vp -4 --vgs -4 --output outputs/check_cutoff.png
V_GS = -4 V -> I_D = 0.0000 mA (cutoff)

$ python src/main.py --idss 8 --vp -4 --vgs -2 --output outputs/check_vgs.png
V_GS = -2 V -> I_D = 2.0000 mA (shockley)

$ python src/main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
I_DQ = 2.0000 mA
V_GSQ = -2.0000 V  (check: -I_DQ*R_S = -2.0000 V)
V_DSQ = 9.0000 V
Status: VALID
Note: V_DSQ=9.0000 V >= V_GSQ-V_P=2.0000 V (saturation model OK)

$ python src/main.py --idss 8 --vp -4 --vdd 6 --rd 2 --rs 1
I_DQ = 2.0000 mA
V_GSQ = -2.0000 V
V_DSQ = 0.0000 V
Status: WARNING: model not applicable
Note: V_DSQ=0.0000 V < V_GSQ-V_P=2.0000 V; Shockley saturation assumption fails. Model not applicable.

$ python src/main.py --idss 8 --vp 2
ERROR: VP must be negative for N-channel JFET (got 2.0)   [exit 1]

$ python src/main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 0
ERROR: RS must be greater than 0 (got 0.0)                [exit 1]

$ python src/main.py --idss 12 --vp -3
Transfer samples: 101 points from V_P=-3 V to 0 V
V_GS=0 -> I_D=12 mA; V_GS=V_P -> I_D=0 mA                (กราฟเปลี่ยนจริง)
```

## ตารางตรวจสอบ (Input → Expected → Observed → PASS/FAIL)

| Case | Input / เงื่อนไข | Expected | Observed | ผล |
|---|---|---|---|---|
| J1 | `IDSS=8, VP=-4, VGS=0` | `ID = IDSS = 8 mA` | `8.0000 mA (shockley)` | **PASS** |
| J2 | `IDSS=8, VP=-4, VGS=-4 (=VP)` | `ID ≈ 0 mA` (cutoff) | `0.0000 mA (cutoff)` | **PASS** |
| J3 | `IDSS=8, VP=-4, VGS=-2` | `8(1-(-2)/(-4))² = 2 mA` | `2.0000 mA (shockley)` | **PASS** |
| J4 | `VDD=15, RD=2, RS=1, IDSS=8, VP=-4` | Q ตรง `VGS=-ID·RS`, `VDS≥VGS-VP`, status VALID | `IDQ=2, VGSQ=-2, VDSQ=9, VALID` | **PASS** |
| J5 | เฉพาะ `VDD=6` (อื่นเหมือน J4) | ต้องมี Warning (ใช้ Shockley ไม่ได้) | `VDSQ=0 < 2 → WARNING: model not applicable` | **PASS** |
| J6 | `VP=2` / `RS=0` | Error ที่อ่านได้ ไม่ traceback | `ERROR: VP must be negative…` / `ERROR: RS must be greater than 0` | **PASS** |
| J7 | `IDSS=12, VP=-3` | เปลี่ยน input → กราฟ/ค่าเปลี่ยน | `VGS=0 → 12 mA`, ช่วง `-3…0 V` | **PASS** |

## การคำนวณอ้างอิงด้วยมือ (อย่างน้อย 1 Transfer + 1 Self-Bias)

### Transfer — J3 (`VGS = -2 V`)
```
ID = IDSS (1 - VGS/VP)^2
   = 8 (1 - (-2)/(-4))^2
   = 8 (1 - 0.5)^2
   = 8 (0.5)^2 = 2 mA        ← ตรงกับโปรแกรม (2.0000 mA)
```

### Self-Bias — J4
สมการที่ต้องสอดคล้องพร้อมกัน (mA/kΩ/V):
```
ID = 8 (1 - VGS/(-4))^2
VGS = -ID·RS = -ID·(1 kΩ)

แทน VGS=-2 V → ID = 2 mA  และ  -ID·RS = -2·1 = -2 V =s VGS  ✓
(นี่คือ physical root เพราะ V_P=-4 ≤ VGS=-2 ≤ 0; root อื่นของสมการอยู่นอกช่วงจึงไม่เลือก)

VDS = VDD - ID(RD+RS) = 15 - 2(2+1) = 9 V
เงื่อนไข saturation: VDS ≥ VGS - VP = -2 - (-4) = 2 V
9 ≥ 2  ✓  → status VALID
```

### กรณีเตือน — J5 (`VDD = 6 V`)
```
ID, VGS เท่าเดิม (2 mA, -2 V) เพราะขึ้นกับ RS ไม่ใช่ VDD
VDS = 6 - 2(2+1) = 0 V
0 ≥ 2 ? ไม่ผ่าน → WARNING: model not applicable
(โปรแกรมไม่แสดงค่านี้เป็น Q-point ที่เชื่อถือได้)
```

## ตรวจกราฟ (AC-07)
`outputs/self_bias_analysis.png` มีครบ: แกน `I_D (mA)` / `V_GS (V)`, เส้น Shockley, จุด `0.3VP=-1.2 V`, `0.5VP=-2 V`, เส้น load `I_D=-V_GS/R_S` (แบบเส้นประ), และจุด `Q(-2 V, 2 mA)` — มาจากการรันจริงของ J4 ไม่ใช่ภาพที่ AI วาดแทนค่าคำนวณ

## สรุป
รันครบ 7 กรณี ผ่านทั้งหมด (ไม่มี FAIL) มีการคำนวณอ้างอิงด้วยมือ 1 กรณี transfer (J3) และ 1 กรณี self-bias (J4) พร้อมอธิบายการเลือก physical root และแสดง warning เมื่อโมเดลใช้ไม่ได้ (J5)
