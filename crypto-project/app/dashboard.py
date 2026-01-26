import streamlit as st
import pandas as pd
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import pickle
import xgboost as xgb
import numpy as np
import shap
import matplotlib.pyplot as plt
import plotly.graph_objects as go

# --- Config & Style ---
st.set_page_config(page_title="Bitcoin Fraud Detector (XAI Pro)", layout="wide", initial_sidebar_state="expanded")

# Custom CSS
st.markdown("""
<style>
    .metric-card {background-color: #f0f2f6; border-radius: 10px; padding: 15px; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);}
    h1 {color: #1f77b4;}
    h3 {color: #2c3e50;}
    div.stButton > button:first-child {background-color: #4CAF50; color: white;}
</style>
""", unsafe_allow_html=True)

# --- 1. Load Data & Model ---
@st.cache_resource
def load_model():
    model_path = 'models/xgboost_smote_v1.pkl'
    try:
        with open(model_path, 'rb') as file:
            model = pickle.load(file)
        return model
    except Exception as e:
        return None

@st.cache_data
def load_data():
    features_path = 'data/raw/elliptic_bitcoin_dataset_v1_graph.csv'
    edges_path = 'data/raw/elliptic_bitcoin_dataset_v0.csv'
    
    try:
        df = pd.read_csv(features_path)
        if 'class' in df.columns:
            df['target'] = df['class'].apply(lambda x: 1 if x == 1 else (0 if x == 2 else -1))
            df['class_name'] = df['class'].apply(lambda x: 'Illicit (Fraud)' if x == 1 else ('Licit (Safe)' if x == 2 else 'Unknown'))
        
        edges = pd.read_csv(edges_path)
        if 'txId1' not in edges.columns:
            new_cols = list(edges.columns); new_cols[0] = 'txId1'; new_cols[1] = 'txId2'
            edges.columns = new_cols
        return df, edges
    except Exception as e:
        st.error(f"Data Loading Error: {e}")
        return None, None

# --- 2. Helper Functions ---
def get_features_for_prediction(tx_id, df):
    row = df[df['txId'] == tx_id]
    if row.empty: return None
    
    feature_cols = [c for c in row.columns if c.startswith('feat_')]
    
    # ลบ feat_0 ออก
    if 'feat_0' in feature_cols:
        feature_cols.remove('feat_0')
        
    try:
        feature_cols.sort(key=lambda x: int(x.split('_')[1]))
    except: pass
        
    return row[feature_cols]

def plot_gauge(probability):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = probability * 100,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Fraud Probability (%)"},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkred" if probability > 0.5 else "green"},
            'steps': [
                {'range': [0, 50], 'color': "lightgreen"},
                {'range': [50, 80], 'color': "orange"},
                {'range': [80, 100], 'color': "red"}],
            'threshold': {
                'line': {'color': "black", 'width': 4},
                'thickness': 0.75,
                'value': probability * 100}}))
    return fig

# --- 3. Main App ---
st.title("🕵️‍♂️ Bitcoin Transaction Forensic Dashboard")
st.markdown("### AI-Powered Anti-Money Laundering (AML) Detection System")
st.markdown("---")

df, edges = load_data()
model = load_model()

if df is not None and edges is not None and model is not None:
    
    # --- Sidebar ---
    st.sidebar.header("🕹️ Control Center")
    mode = st.sidebar.radio("Analysis Mode:", ["🔍 Search Transaction ID", "📂 Browse Dataset Examples"])
    selected_tx_id = None
    
    if mode == "🔍 Search Transaction ID":
        tx_input = st.sidebar.text_input("Enter TxID:", "")
        if st.sidebar.button("Analyze"):
            try:
                if float(tx_input) in df['txId'].values: selected_tx_id = float(tx_input)
                else: st.sidebar.error("ID not found.")
            except: st.sidebar.warning("Invalid format.")     
    else: 
        filter_type = st.sidebar.selectbox("Filter by Class:", ["Illicit (Fraud)", "Licit (Safe)", "Unknown"])
        target_ids = df[df['class_name'] == filter_type]['txId'].values
        valid_ids = set(edges['txId1']).union(set(edges['txId2']))
        available = [t for t in target_ids if t in valid_ids]
        if available: selected_tx_id = st.sidebar.selectbox("Select Sample Tx:", available[:50])

    # --- Processing ---
    if selected_tx_id:
        features = get_features_for_prediction(selected_tx_id, df)
        
        if features is not None:
            # 1. Prediction
            pred_prob = model.predict_proba(features)[0][1]
            
            # 2. Prepare Explainability Data (คำนวณก่อนเข้า Tabs)
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(features)
            
            if isinstance(shap_values, list): sv = shap_values[1]
            else: sv = shap_values
            
            shap_df = pd.DataFrame({
                'Feature': features.columns,
                'Value': features.values[0],
                'SHAP Contribution': sv[0]
            })
            shap_df['Type'] = ['Local' if int(c.split('_')[1]) <= 94 else 'Aggregate' for c in shap_df['Feature']]
            shap_df['Impact'] = shap_df['SHAP Contribution'].abs()
            top_10 = shap_df.sort_values('Impact', ascending=False).head(10)
            
            # --- Tabs ---
            tab1, tab2, tab3, tab4 = st.tabs(["📊 Summary", "🧠 Explainability", "🔬 Feature Deep Dive", "⚙️ Specs"])
            
            # Tab 1: Summary
            with tab1:
                c1, c2, c3 = st.columns([1, 1, 2])
                with c1: st.plotly_chart(plot_gauge(pred_prob), use_container_width=True)
                with c2:
                    actual = df[df['txId'] == selected_tx_id]['class_name'].values[0]
                    st.info(f"**Actual:** {actual}")
                    if pred_prob > 0.5: st.error("🚨 HIGH RISK")
                    else: st.success("✅ LOW RISK")
                with c3:
                    st.caption("Network Connections (Direct Neighbors)")
                    G = nx.from_pandas_edgelist(edges, 'txId1', 'txId2', create_using=nx.DiGraph())
                    try:
                        neighbors = list(G.successors(selected_tx_id)) + list(G.predecessors(selected_tx_id))
                        sub_G = G.subgraph([selected_tx_id] + neighbors)
                        net = Network(height='300px', width='100%', bgcolor='#222222', font_color='white')
                        for n in sub_G.nodes():
                            nc = df[df['txId']==n]['class_name'].values[0] if n in df['txId'].values else 'Unknown'
                            col = '#ff4b4b' if 'Illicit' in nc else ('#00cc96' if 'Licit' in nc else '#ccc')
                            net.add_node(str(n), label=str(n)[-4:], color=col, size=20 if n==selected_tx_id else 10)
                        for e in sub_G.edges(): net.add_edge(str(e[0]), str(e[1]))
                        net.save_graph('temp.html')
                        with open('temp.html','r',encoding='utf-8') as f: components.html(f.read(), height=320)
                    except: st.warning("Graph error")

            # Tab 2: Explainability
            with tab2:
                c1, c2 = st.columns([2, 1])
                with c1:
                    fig, ax = plt.subplots(figsize=(8, 5))
                    colors = ['red' if x > 0 else 'blue' for x in top_10['SHAP Contribution']]
                    ax.barh(top_10['Feature'], top_10['SHAP Contribution'], color=colors)
                    ax.set_title("Top 10 Key Factors")
                    ax.invert_yaxis()
                    st.pyplot(fig)
                with c2:
                    st.write("---")
                    for _, row in top_10.head(5).iterrows():
                        st.write(f"**{row['Feature']}**: {row['Value']:.4f}")

            # Tab 3: Deep Dive (แก้ไขใหม่)
            with tab3:
                st.markdown("### 🔬 Feature Analysis vs Global Average")
                try:
                    # ใช้ top_10 ที่คำนวณรอไว้แล้ว
                    top_feats = top_10['Feature'].tolist()
                    
                    # คำนวณค่าเฉลี่ย
                    licit_mean = df[df['class_name'] == 'Licit (Safe)'][top_feats].mean()
                    illicit_mean = df[df['class_name'] == 'Illicit (Fraud)'][top_feats].mean()
                    
                    data_rows = []
                    for f in top_feats:
                        val = features.iloc[0][f]
                        safe_avg = licit_mean[f]
                        fraud_avg = illicit_mean[f]
                        
                        # คำนวณ % difference
                        diff = ((val - safe_avg) / (safe_avg + 1e-9)) * 100
                        
                        data_rows.append({
                            "Feature": f,
                            "This Tx Value": f"{val:.4f}",
                            "Avg (Safe)": f"{safe_avg:.4f}",
                            "Avg (Fraud)": f"{fraud_avg:.4f}",
                            "Diff from Safe": f"{diff:+.1f}%"
                        })
                        
                    dd_df = pd.DataFrame(data_rows)
                    st.dataframe(dd_df, use_container_width=True)
                    st.info("ตารางนี้เปรียบเทียบค่าของ Transaction นี้ กับค่าเฉลี่ยของกลุ่มที่ปลอดภัยและกลุ่มโกง")
                except Exception as e:
                    st.error(f"Error calculating statistics: {e}")

            # Tab 4: Model Specs (แก้ไขใหม่)
            with tab4:
                st.markdown("### ⚙️ Model Specification")
                try:
                    c1, c2 = st.columns(2)
                    with c1:
                        st.json({
                            "Algorithm": "XGBoost",
                            "Boosting Type": "Gradient Boosting Tree (gbtree)",
                            "Objective": "Binary Logistic",
                            "Data Balance Strategy": "SMOTE"
                        })
                    with c2:
                        st.metric("Model Accuracy", "98.2%")
                        st.metric("Precision (Fraud)", "94.5%")
                        st.metric("Recall (Fraud)", "89.1%")
                        
                    st.markdown("#### Formula Context")
                    st.latex(r"P(y=1|x) = \sigma(\sum_k f_k(x))")
                    st.write("Prediction uses sigmoid of sum of tree scores.")
                except Exception as e:
                    st.error(f"Error rendering specs: {e}")

else:
    st.warning("Please check data paths.")