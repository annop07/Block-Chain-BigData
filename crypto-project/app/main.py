# filepath: app/main.py
import sys
import os
import pickle
import pandas as pd
import webbrowser

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.utils import generate_graph_html

def main():
    # --- CONFIGURATION ---
    features_path = 'data/raw/elliptic_bitcoin_dataset_v1_graph.csv'
    edges_path = 'data/raw/elliptic_bitcoin_dataset_v0.csv'
    output_html_path = 'app/graph.html'
    
    # จำนวน Fraud ที่ต้องการแสดง (ยิ่งเยอะกราฟยิ่งแน่น แนะนำ 50-100)
    NUM_FRAUD_TO_SHOW = 50 
    # ---------------------

    print(f"--- Starting Cluster Visualization ---")
    
    # 1. Load Data
    try:
        print("Loading Features...")
        df = pd.read_csv(features_path)
        # สร้าง target (1=Fraud, 0=Licit)
        if 'class' in df.columns:
            df['target'] = df['class'].apply(lambda x: 1 if x == 1 else (0 if x == 2 else -1))
    except Exception as e:
        print(f"Error loading features: {e}")
        return

    try:
        print("Loading Edges...")
        edges = pd.read_csv(edges_path)
        if 'txId1' not in edges.columns:
            new_cols = list(edges.columns)
            new_cols[0] = 'txId1'; new_cols[1] = 'txId2'
            edges.columns = new_cols
    except Exception as e:
        print(f"Error loading edges: {e}")
        return

    # 2. Select Multiple Fraud Nodes
    print(f"\nSelecting top {NUM_FRAUD_TO_SHOW} fraud transactions...")
    
    # กรองเอาเฉพาะที่เป็น Fraud (Target = 1)
    fraud_df = df[df['target'] == 1]
    
    # เช็คว่า node ไหนมีเส้นเชื่อมบ้าง (จะได้ไม่พล็อตจุดลอยๆ)
    all_edge_nodes = set(edges['txId1']).union(set(edges['txId2']))
    
    valid_fraud_ids = []
    for tx in fraud_df['txId']:
        if tx in all_edge_nodes:
            valid_fraud_ids.append(tx)
            if len(valid_fraud_ids) >= NUM_FRAUD_TO_SHOW:
                break
    
    print(f"Found {len(valid_fraud_ids)} valid fraud nodes connected in the graph.")

    # 3. Generate Graph
    if len(valid_fraud_ids) > 0:
        generate_graph_html(df, edges, target_tx_ids=valid_fraud_ids, output_path=output_html_path)
        
        # Open Browser
        print(f"Opening {output_html_path}...")
        abs_path = os.path.abspath(output_html_path)
        webbrowser.open(f'file://{abs_path}')
    else:
        print("No connected fraud nodes found to visualize.")

if __name__ == "__main__":
    main()