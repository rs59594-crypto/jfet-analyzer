# Lab 06 Validation — FET Bias & Q-Point Analyzer

หน่วยทั้งหมด: V, kΩ, mA, mA/V² · ผลด้านล่างมาจากการรันจริงผ่าน Flask test client (`python -m unittest` / `app.test_client()`) และคำนวณอ้างอิงด้วยมือ

## 1 · Coverage EE01–EE09 (ผ่านทั้ง 9 กรณี)

| Case | อุปกรณ์ / ไบอัส | I_DQ (mA) | V_GSQ (V) | V_DSQ (V) | V_G / V_S / V_D (V) | Status |
|---|---|---:|---:|---:|---|---|
| EE01 | JFET Fixed (`V_G=-2`) | 2.0000 | −2.0000 | 9.0000 | −2 / 0 / 11 | VALID |
| EE02 | JFET Self | 2.0000 | −2.0000 | 9.0000 | 0 / 2 / 11 | VALID |
| EE03 | JFET Divider | 4.1270 | −1.1270 | 6.7460 | 3 / 4.127 / 10.873 | VALID |
| EE04 | d-MOSFET Fixed (`V_G=+1`) | 12.5000 | +1.0000 | 8.7500 | 1 / 0 / 8.75 | VALID |
| EE05 | d-MOSFET Self | 2.0000 | −2.0000 | 14.0000 | 0 / 2 / 14 | VALID |
| EE06 | d-MOSFET Divider | 11.2660 | +0.7468 | 7.1138 | 3 / 2.2532 / 9.3670 | VALID |
| EE07 | e-MOSFET Fixed | 4.0000 | +4.0000 | 7.0000 | 4 / 0 / 7 | VALID |
| EE08 | e-MOSFET Divider | 2.0000 | +4.0000 | 10.0000 | 5 / 1 / 11 | VALID |
| EE09 | e-MOSFET Drain Feedback | 4.0000 | +4.0000 | 4.0000 | 4 / 0 / 4 | VALID |

## 2 · Equation Consistency (อ้างอิงด้วยมือ 3 ชนิด)

### JFET — EE02 (ต่อจาก Lab 5)
```
V_GS = -I_D*R_S = -I_D(1)
I_D = 8(1 - V_GS/(-4))^2
แทน I_D=2 mA → V_GS=-2 V,  8(1-(-2)/(-4))^2 = 8(0.5)^2 = 2 mA  ✓
V_DS = 15 - 2(2+1) = 9 V  >= V_GS-V_P = -2-(-4)=2 V  ✓ VALID
```

### d-MOSFET — EE04 (`V_GS=+1 V`)
```
I_D = 8(1 - 1/(-4))^2 = 8(1.25)^2 = 12.5 mA  ✓
V_DS = 15 - 12.5(0.5) = 8.75 V  >= V_GS-V_P = 1-(-4)=5 V  ✓ VALID
```

### e-MOSFET — EE08 (Divider)
```
V_G = 15*100/(200+100) = 5 V
V_GS = 5 - I_D(0.5)
I_D = 0.5(V_GS - 2)^2
แทน I_D=2 → V_GS=5-1=4 V,  0.5(4-2)^2=2 mA  ✓
V_DS = 15 - 2(2+0.5) = 10 V  >= V_GS-V_T = 4-2=2 V  ✓ VALID
```

### e-MOSFET — EE09 (Drain Feedback)
```
V_GS ≈ V_D = 12 - 2 I_D
I_D = 1(V_GS-2)^2
แทน I_D=4 → V_GS=12-8=4 V,  (4-2)^2=4 mA  ✓
V_DS = 4 V >= V_GS-V_T = 2 V  ✓ VALID
```

## 3 · Graphical Q-point (ER-04)
ทุกกรณีแสดงกราฟ 2 แยกจากชุด input เดียวกัน:
- **A · Transfer Curve × Bias Line** บนแกน `V_GS (V)` / `I_D (mA)` → จุดตัด `(V_GSQ, I_DQ)` ตรงกับตารางด้านบน (เช่น EE02 −2 V, 2 mA)
- **B · DC Drain Load Line** บนแกน `V_DS (V)` / `I_D (mA)` → `Q(V_DSQ, I_DQ)` อยู่บนเส้น `V_DS = V_DD − I_D(R_D+R_S)` (เช่น EE02 9 V, 2 mA)
- ไม่นำ Shockley ไปตัดกับ drain load line บนแกนที่ต่างกัน

## 4 · Parameter Sensitivity (ER-01)

เปลี่ยนเฉพาะ `R_S` ของ EE02 จาก `1 → 2 kΩ` (ค่าอื่นคงเดิม):

| R_S (kΩ) | Bias line | I_DQ (mA) | V_GSQ (V) | V_DSQ (V) |
|---:|---|---:|---:|---:|
| 1 | `I_D = -V_GS/1` | 2.0000 | −2.0000 | 9.0000 |
| 2 | `I_D = -V_GS/2` | 1.2192 | −2.4384 | 10.1231 |

**ทิศทาง:** เพิ่ม `R_S` → ความชันเส้น bias ลดลง → `I_DQ` ลดลง → `V_GSQ` ติดลบมากขึ้น → `V_DSQ` เพิ่มขึ้น (สอดคล้องสมการ)

## 5 · Model Limits / Cutoff (ER-02)

| กรณีทดสอบ | ผลที่ได้ | เหตุผลทางอิเล็กทรอนิกส์ |
|---|---|---|
| EE02 แต่ `V_DD=6 V` | `WARNING: region not satisfied` | `V_DS=0 V < V_GS−V_P=2 V` → shockley saturation ใช้ไม่ได้ ห้ามยืนยัน Q |
| EE07 แต่ `V_G=1 V` | `CUTOFF` (`I_D=0`) | `V_GS=1 V ≤ V_T=2 V` → e-MOSFET ไม่นำกระแส |
| EE02 แต่ `R_S=0` | `ERROR` (แจ้งผลไม่ได้) | `R_S > 0` จำเป็นสำหรับสมการ self-bias `V_GS=−I_D·R_S` |

## 6 · หมายเหตุการออกแบบของระบบ
- Web UI เลือก FET 3 ตระกูล + ไบอัส 4 แบบได้ผ่าน dropdown และปรับค่าพารามิเตอร์แล้วกดคำนวณใหม่ทุกครั้ง (ไม่มีค่าคงที่ฝังไว้)
- Schematic แสดงสัญลักษณ์ JFET (ลูกศรเข้าช่องนำ) ต่างจาก MOSFET ( insulated gate ) และแสดง `R_G, R_D, R_S, R1, R2, V_G` ตามวงจรที่เลือก
- `R_G` ไม่ปรากฏในสมการ DC เพราะ `I_G ≈ 0`
