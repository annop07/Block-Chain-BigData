# วิธีดาวน์โหลดข้อมูลจาก Kaggle

## ขั้นตอนที่ 1: ตั้งค่า Kaggle API

### 1.1 สร้าง API Token
1. เข้า [Kaggle Account Settings](https://www.kaggle.com/settings/account)
2. เลื่อนลงมาที่ส่วน **API**
3. คลิก **"Create New Token"**
4. ไฟล์ `kaggle.json` จะถูกดาวน์โหลดอัตโนมัติ

### 1.2 วางไฟล์ Credentials
```bash
# สร้างโฟลเดอร์ .kaggle (ถ้ายังไม่มี)
mkdir -p ~/.kaggle

# ย้ายไฟล์ kaggle.json ไปยังโฟลเดอร์ .kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/

# ตั้งสิทธิ์ให้ถูกต้อง (สำคัญ!)
chmod 600 ~/.kaggle/kaggle.json
```

## ขั้นตอนที่ 2: ติดตั้ง Kaggle CLI

```bash
pip install kaggle
```

## ขั้นตอนที่ 3: ดาวน์โหลดข้อมูล

### วิธีที่ 1: ใช้ Script อัตโนมัติ (แนะนำ)
```bash
cd crypto-project
python scripts/download_data.py
```

### วิธีที่ 2: ดาวน์โหลดด้วยตนเอง
```bash
# ดาวน์โหลดและแตกไฟล์อัตโนมัติ
kaggle datasets download -d filmlove55za/blockchain-bigdata -p data/raw --unzip
```

### วิธีที่ 3: ดาวน์โหลดผ่าน Web Browser
1. ไปที่ https://www.kaggle.com/datasets/filmlove55za/blockchain-bigdata
2. คลิกปุ่ม **Download**
3. แตกไฟล์ zip
4. วางไฟล์ทั้งหมดใน `crypto-project/data/raw/`

## ตรวจสอบไฟล์ที่ดาวน์โหลด

หลังจากดาวน์โหลดเสร็จ คุณควรมีไฟล์เหล่านี้ใน `data/raw/`:

```
data/raw/
├── elliptic_txs_classes.csv
├── elliptic_txs_edgelist.csv
├── elliptic_txs_features.csv
└── ... (ไฟล์อื่นๆ ถ้ามี)
```

## Troubleshooting

### ❌ Error: "401 - Unauthorized"
- ตรวจสอบว่าไฟล์ `~/.kaggle/kaggle.json` อยู่ในตำแหน่งที่ถูกต้อง
- ตรวจสอบสิทธิ์ไฟล์: `ls -la ~/.kaggle/kaggle.json` (ควรเป็น `-rw-------`)

### ❌ Error: "403 - Forbidden"
- ตรวจสอบว่าคุณได้ Accept Terms ของ Dataset บน Kaggle แล้ว
- ไปที่ https://www.kaggle.com/datasets/filmlove55za/blockchain-bigdata และคลิก "Download" ครั้งแรก

### ❌ Error: "kaggle: command not found"
- ติดตั้ง Kaggle CLI: `pip install kaggle`
- หรือใช้: `python -m pip install kaggle`

## ลิงก์ที่เกี่ยวข้อง

- 📊 [Dataset บน Kaggle](https://www.kaggle.com/datasets/filmlove55za/blockchain-bigdata)
- 📖 [Kaggle API Documentation](https://github.com/Kaggle/kaggle-api)
