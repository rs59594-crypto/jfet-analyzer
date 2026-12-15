# Design — jfet-analyzer (Lab 05)

## Problem Statement
ผู้ใช้ (ผู้เขียนโค้ด/นักศึกษา) ต้องการแบบจำลอง N-channel JFET DC self-bias ที่คำนวณ transfer characteristic ตามสมการ Shockley และหาจุดทำงาน Q จากการตัดกันกับเส้น self-bias ได้จากค่าที่ป้อนเอง โดยไม่ต้องคำนวณด้วยมือและตรวจสอบผลได้ทันที ประโยชน์ที่ได้คือเห็นความสัมพันธ์ `I_D–V_GS` และจุด `V_GSQ, I_DQ` พร้อมการแจ้งเตือนเมื่อแบบจำลองใช้ไม่ได้ จึงเข้าใจขอบเขตของสมการและไม่หลงเชื่อค่าที่ผิดทางฟิสิกส์

## Functional Requirements (FR)
- **FR-01 — Transfer model:** รับ `I_DSS` (mA), `V_P` (V, < 0) และช่วง `V_GS` (`V_P ≤ V_GS ≤ 0`) คืนชุดข้อมูล `(V_GS, I_D)` จาก `I_D = I_DSS (1 − V_GS/V_P)^2` รวมถึงกรณี `V_GS ≤ V_P` = cutoff (`I_D ≈ 0`)
- **FR-02 — Transfer plot:** พล็อต `I_D (mA) vs V_GS (V)` ครอบคลุม `V_P → 0 V` และไฮไลต์จุด `0.3 V_P`, `0.5 V_P` บนกราฟ
- **FR-03 — Self-bias solver:** รับ `V_DD (V), R_D (kΩ), R_S (kΩ), I_DSS (mA), V_P (V)` แก้สมการที่สอดคล้อง `I_D = I_DSS(1−V_GS/V_P)^2` กับ `V_GS = −I_D·R_S` เลือก **physical root** ที่ `V_P ≤ V_GS ≤ 0` คืน `V_GSQ`, `I_DQ`
- **FR-04 — Region check & warning:** คำนวณ `V_DSQ = V_DD − I_DQ(R_D + R_S)` ตรวจ `V_DS ≥ V_GS − V_P` คืน status `VALID` หรือ `WARNING: model not applicable` (เช่น กรณี `V_DD = 6 V`)
- **FR-05 — Self-bias load line & Q marker:** วาดเส้นตรง `I_D = −V_GS/R_S` บนแกน `I_D(mA)–V_GS(V)` เดียวกับกราฟ transfer และทำเครื่องหมายจุดตัด `Q(V_GSQ, I_DQ)`
- **FR-06 — Circuit diagram from input:** วาดภาพวงจร self-bias (`VDD–RD–JFET–RS–GND`, gate ผ่าน `RG` ลง GND) โดยมี label ค่าที่ป้อน (`VDD, RD, RS`) อ่านจาก input เดียวกับที่ใช้คำนวณ

## Non-functional Requirements (NFR)
- **NFR-01 — Units:** ใช้ **mA / kΩ / V** ตลอดระบบ (ห้ามผสม A/Ω); แสดงหน่วยกำกับแกนกราฟ ตาราง และ label วงจรทุกค่า
- **NFR-02 — Fail clearly:** ป้อน `V_P ≥ 0`, `I_DSS ≤ 0`, `R_S ≤ 0`, `R_D ≤ 0`, `V_DD ≤ 0` หรือ `V_GS > 0` → แสดง error ที่อ่านได้ (ไม่ traceback) และไม่แสดงผลลัพธ์ปลอม
- **NFR-03 — Reproducible CLI:** รันด้วยคำสั่งเดียว (`python src/main.py ...`) ได้ผลลัพธ์และไฟล์กราฟซ้ำได้ ไม่ต้องใช้ web framework/SPICE

## Acceptance Criteria (AC)
| # | Input → Expected Behavior |
|---|---|
| AC-01 | `IDSS=8 mA, VP=−4 V, VGS=0` → `ID = 8 mA` (= IDSS) |
| AC-02 | `IDSS=8 mA, VP=−4 V, VGS=−4 V (=VP)` → `ID ≈ 0 mA` (cutoff) |
| AC-03 | `IDSS=8 mA, VP=−4 V, VGS=−2 V` → `ID = 8(1−(−2)/(−4))² = 2 mA` และตรงกับโปรแกรม |
| AC-04 | `VDD=15V, RD=2kΩ, RS=1kΩ, IDSS=8mA, VP=−4V` → solve Q, `VGS=−ID·RS`, แสดง `VDSQ` + status `VALID` |
| AC-05 | เปลี่ยนเป็น `VDD=6V` (อื่นคงเดิม) → แสดง `WARNING: model not applicable` แทนการอ้าง Q-point ที่เชื่อถือได้ |
| AC-06 | `VP ≥ 0` หรือ `VGS > 0` → error message ที่อ่านได้ (ไม่ traceback) |
| AC-07 | กราฟมีแกน `I_D (mA)`, `V_GS (V)`, เส้น self-bias, จุด `0.3VP/0.5VP` และ Q ครบ |

## Out-of-Scope
AC analysis, MOSFET/JMOSFET, web framework (Flask ฯลฯ), ngspice/SPICE, Playwright, GUI แบบเต็ม, การใช้ Pandas/SciPy (ใช้ standard library + matplotlib พอ)

## Input / Output Contract
| รายการ | หน่วย | ช่วง/ข้อกำหนด | หมายเหตุ |
|---|---|---|---|
| `I_DSS` | mA | > 0 | พารามิเตอร์อุปกรณ์ (โจทย์กำหนด) |
| `V_P` | V | < 0 | `V_GS(off)` ของ N-channel |
| `V_GS` (transfer sweep) | V | `V_P ≤ V_GS ≤ 0` | นอกช่วง → cutoff/error ตาม case |
| `V_DD` | V | > 0 | แหล่งจ่าย self-bias |
| `R_D`, `R_S` | kΩ | > 0 | `R_G` กำหนดเป็น large resistor (IG≈0 → VG≈0) |
| `I_D`, `I_DQ` | mA | คำนวณ | แสดงผล |
| `V_GSQ` | V | `V_P ≤ V_GSQ ≤ 0` | แสดงผล |
| `V_DSQ` | V | คำนวณ | ใช้ตรวจ region |
| Status | — | `VALID` / `WARNING: model not applicable` | ต้องแสดงเสมอ |

## Architecture / Data Flow (Diagram)
```mermaid
flowchart LR
    A[User Inputs<br/>CLI: IDSS, VP, VGS / VDD, RD, RS] --> B[Validate<br/>units mA/kΩ/V, ranges]
    B -->|invalid| E[Readable Error]
    B --> C1[Transfer Model<br/>ID(VGS) + curve samples]
    B --> C2[Self-Bias Solver<br/>physical root Q + load line]
    C1 --> D[Results<br/>table + plot + circuit diagram]
    C2 --> D
    D --> F[Region Check<br/>VDS >= VGS - VP]
    F -->|pass| G[VALID]
    F -->|fail| H[WARNING: model not applicable]
    D --> I[Student Verify<br/>AC-01..AC-07 in validation.md]
```

หน้าที่โมดูล (จะ implement ใน Step 5–6):
- `src/jfet_model.py` — ฟังก์ชัน transfer รับ `(IDSS, VP, VGS)` → `ID` และสร้างชุดข้อมูลกราฟ
- `src/self_bias.py` — solver หา physical root, `VGSQ/IDQ/VDSQ`, load line และ region status
- `src/main.py` — parse CLI, เรียก validate → model → plot/diagram → แสดงผล
- `src/plot_transfer.py` — วาด transfer (+ load line และ Q เมื่อส่ง self-bias)
- `src/circuit.py` — วาดวงจร self-bias พร้อม label จาก input
- `outputs/transfer_curve.png` — กราฟ transfer (Step 5)
- `outputs/self_bias_analysis.png` — กราฟ transfer + เส้น load + Q (Step 6)
- `outputs/circuit.png` — ภาพวงจรจากค่าที่ป้อน (Step 6)

## Design Decision
เลือกโครงสร้างแยก **Transfer Model** ออกจาก **Self-Bias Solver** เพียงแต่ทั้งคู่ใช้ input contract เดียวกัน (mA/kΩ/V) ทำให้รัน/ตรวจทีละส่วนได้ตาม Step 5 แล้ว Step 6 และยังตรวจ physical root/region ได้ก่อนแสดงผล เลือก matplotlib เป็นตัววาดกราฟและใช้ standard library สำหรับคำนวณ (bisection) เพื่อไม่เพิ่ม dependency ที่ไม่จำเป็น

**Design reviewed and approved by me** — เหตุผล: ไดอะแกรมสอดคล้องกับ minimum features ที่ฉันเขียนใน ideas.md (สมการ Shockley + เส้น load + กราฟ + วงจร) และครอบคลุมข้อกำหนด warning ที่ฉันยืนยันใน Step 2 แล้ว
