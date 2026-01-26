# filepath: src/features.py
import pandas as pd

def load_data(features_path, edges_path):
    print("Loading data...")
    # โหลด Features (สมมติว่าไม่มี Header ในไฟล์ features ตามปกติของ Elliptic)
    # แต่ถ้าไฟล์คุณมี header แล้ว ให้ลบ header=None ออก
    df_features = pd.read_csv(features_path) 
    df_edges = pd.read_csv(edges_path)
    
    # เปลี่ยนชื่อ column ให้จัดการง่าย (ปรับตามไฟล์จริงของคุณ)
    # สมมติว่า col แรกคือ txId, col สองคือ time_step, col สุดท้ายคือ class
    # ถ้า dataset คุณมีชื่อ col มาแล้ว ให้ข้ามบรรทัด rename ไปได้เลย
    
    # กรองเฉพาะ Class ที่รู้ผล (1=Illicit, 2=Licit)
    # Map: 1->1 (Fraud), 2->0 (Clean)
    labeled_df = df_features[df_features['class'].isin([1, 2])].copy()
    labeled_df['target'] = labeled_df['class'].map({1: 1, 2: 0})
    
    return labeled_df, df_edges