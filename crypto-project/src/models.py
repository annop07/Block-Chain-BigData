# filepath: src/models.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE
from xgboost import XGBClassifier
from sklearn.metrics import classification_report

def train_model_with_smote(X, y):
    print("Splitting data and applying SMOTE...")
    # 1. Split ก่อน SMOTE (สำคัญมาก!)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # 2. SMOTE เฉพาะ Train set
    smote = SMOTE(random_state=42)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train, y_train)
    print(f"Train shape after SMOTE: {X_train_resampled.shape}")

    # 3. Train XGBoost
    print("Training XGBoost...")
    model = XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42)
    model.fit(X_train_resampled, y_train_resampled)

    # 4. Evaluate
    print("Evaluating...")
    y_pred = model.predict(X_test)
    print(classification_report(y_test, y_pred))
    
    return model, X_test, y_test

def analyze_feature_importance(model, feature_names):
    # ดึงค่า Importance
    importances = model.feature_importances_
    feature_imp_df = pd.DataFrame({'Feature': feature_names, 'Importance': importances})
    feature_imp_df = feature_imp_df.sort_values(by='Importance', ascending=False)

    print("\n--- Top 10 Features ---")
    print(feature_imp_df.head(10))
    
    # Save Graph
    plt.figure(figsize=(10, 6))
    sns.barplot(x='Importance', y='Feature', data=feature_imp_df.head(15))
    plt.title('Top 15 Feature Importance')
    plt.tight_layout()
    plt.savefig('reports/feature_importance.png') # ต้องสร้าง folder reports ไว้ก่อนนะ
    print("Feature importance plot saved to reports/feature_importance.png")