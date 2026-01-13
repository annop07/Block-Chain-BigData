# Crypto Project - Elliptic Bitcoin Transaction Analysis

โปรเจควิเคราะห์ธุรกรรม Bitcoin เพื่อตรวจจับธุรกรรมผิดกฎหมาย (Illicit Transaction Detection) โดยใช้ Elliptic Dataset

## 📊 Dataset

Dataset นี้มาจาก [Kaggle - Blockchain BigData](https://www.kaggle.com/datasets/filmlove55za/blockchain-bigdata)

### ข้อมูลในชุดข้อมูล:
- **203,769 ธุรกรรม Bitcoin**
- **165 features** (93 transaction features + 72 graph features)
- **2 classes**: Illicit (โจร) และ Licit (คนดี)

## 🚀 Getting Started

### 1. Clone Repository

```bash
git clone https://github.com/annop07/Block-Chain-BigData.git
cd Block-Chain-BigData/crypto-project
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Download Dataset

#### Option A: ใช้ Kaggle API (แนะนำ)

```bash
# ติดตั้ง Kaggle CLI
pip install kaggle

# ตั้งค่า Kaggle API credentials
# 1. ไปที่ https://www.kaggle.com/settings/account
# 2. คลิก "Create New Token" ใน API section
# 3. บันทึกไฟล์ kaggle.json ไปที่ ~/.kaggle/kaggle.json
# 4. ตั้งสิทธิ์: chmod 600 ~/.kaggle/kaggle.json

# ดาวน์โหลดข้อมูลอัตโนมัติ
python scripts/download_data.py
```

#### Option B: ดาวน์โหลดด้วยตนเอง

1. ไปที่ https://www.kaggle.com/datasets/filmlove55za/blockchain-bigdata
2. คลิก "Download" 
3. แตกไฟล์และวางใน `data/raw/`

### 4. Run Data Preparation

```bash
jupyter notebook notebooks/1.0-data-prep.ipynb
```

## 📁 Project Structure

```
crypto-project/
├── data/
│   ├── raw/              # ข้อมูลดิบจาก Kaggle (ไม่ถูก track ใน Git)
│   ├── processed/        # ข้อมูลที่ประมวลผลแล้ว
│   └── interim/          # ข้อมูลระหว่างการประมวลผล
├── notebooks/
│   └── 1.0-data-prep.ipynb    # Data preparation notebook
├── scripts/
│   └── download_data.py       # Script ดาวน์โหลดข้อมูลจาก Kaggle
├── reports/
│   └── note-film/             # บันทึกและเอกสารต่างๆ
└── models/               # โมเดล ML ที่เทรนแล้ว
```

## 📝 Features Description

### Transaction Features (feat_1 - feat_93)
- จำนวน Inputs/Outputs
- ค่าธรรมเนียม (Fee)
- ปริมาณ Bitcoin ที่โอน (Volume)
- *หมายเหตุ: ค่าเหล่านี้ถูกทำ Standardization (Z-score) แล้ว*

### Graph Features (feat_94 - feat_165)
- ค่าเฉลี่ยของเงินที่ได้รับจากธุรกรรมก่อนหน้า
- จำนวนโหนดเพื่อนบ้าน (Neighboring Nodes)
- ข้อมูลสรุปจากธุรกรรมที่เชื่อมต่อกัน

รายละเอียดเพิ่มเติม: [`reports/note-film/dataset-features-summary.md`](reports/note-film/dataset-features-summary.md)

## 🔧 Requirements

- Python 3.8+
- pandas
- numpy
- scikit-learn
- jupyter
- kaggle (สำหรับดาวน์โหลดข้อมูล)

## 📚 References

- [Kaggle Dataset](https://www.kaggle.com/datasets/filmlove55za/blockchain-bigdata)
- [Elliptic Dataset Paper](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set)

## 👥 Contributors

- Annop Sangsila (@annop07)

## 📄 License

This project is for educational purposes.
