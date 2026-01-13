# สรุปข้อมูล Dataset - Elliptic Bitcoin Transaction

## ตัวแปรหลัก

### txId (Transaction ID)
- รหัสประจำตัวของธุรกรรมบน Blockchain
- ใช้เป็น Unique Identifier

### class (Original Label)
ค่าดั้งเดิมจากไฟล์ CSV:
- `1` = **Illicit** (ผิดกฎหมาย/โจร)
- `2` = **Licit** (ถูกกฎหมาย/คนดี)
- `unknown` = ไม่ระบุ (ถูก Filter ออกไปแล้วใน V0)

### label (Target Variable)
ค่าที่สร้างใหม่สำหรับเทรนโมเดล:
- `1` = **โจร** (Positive Class)
- `0` = **คนดี** (Negative Class)

---

## Features (165 ตัว)

### feat_1 ถึง feat_93 (93 ตัวแรก)
**คำอธิบาย**: ข้อมูลทางเทคนิคของธุรกรรมนั้นๆ โดยตรง

**ประกอบด้วย**:
- จำนวน Inputs/Outputs
- ค่าธรรมเนียม (Fee)
- ปริมาณ Bitcoin ที่โอน (Volume)

> **หมายเหตุ**: ค่าเหล่านี้ถูกทำ **Standardization (Z-score)** มาแล้ว  
> จึงเห็นค่าเป็นทศนิยม (เช่น -0.14, 1.25) ไม่ใช่จำนวน Bitcoin จริงๆ

### feat_94 ถึง feat_165 (72 ตัวหลัง)
**คำอธิบาย**: ข้อมูลที่สรุปมาจากธุรกรรมที่เชื่อมต่อกัน (Transaction Graph)

**ประกอบด้วย**:
- ค่าเฉลี่ยของเงินที่ได้รับจากธุรกรรมก่อนหน้า
- จำนวนโหนดเพื่อนบ้าน (Neighboring Nodes)
- ข้อมูลสรุปจากธุรกรรมถัดไป

> **สำคัญ**: ข้อมูลชุดนี้ทำให้ Dataset มีความเป็น **Graph** อยู่ในตัวแล้ว  
> เหมาะสำหรับการใช้ Graph Neural Networks (GNN)
