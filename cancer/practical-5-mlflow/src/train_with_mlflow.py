# src/train_with_mlflow.py
"""
Trains multiple model configurations on the Experiment 4 feature set,
logging parameters, metrics, and artifacts to MLflow for each run.
"""
import os

import mlflow
import mlflow.sklearn
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # save plots to files without opening windows
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, ConfusionMatrixDisplay,
)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

# ---------------------------------------------------------
# 1. MLflow configuration
# ---------------------------------------------------------
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000"))
mlflow.set_experiment("cancer-classification-baseline")

# ---------------------------------------------------------
# 2. Load data
# ---------------------------------------------------------
DATA_PATH = "data/processed/cancer_features.csv"
TARGET_COL = "diagnosis"
BIN_COL = "radius_bin"  # text column, not used for training

df = pd.read_csv(DATA_PATH)
print("Dataset shape:", df.shape)

# ---------------------------------------------------------
# 3. Features and target
# ---------------------------------------------------------
FEATURE_COLS = [c for c in df.columns if c not in (TARGET_COL, BIN_COL)]
print("Number of feature columns:", len(FEATURE_COLS))

X = df[FEATURE_COLS].copy()
X = X.fillna(X.median())

label_encoder = LabelEncoder()
y = label_encoder.fit_transform(df[TARGET_COL])

# ---------------------------------------------------------
# 4. Train-test split
# ---------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# ---------------------------------------------------------
# 5. Models
# ---------------------------------------------------------
models = {
    "logistic_regression": LogisticRegression(max_iter=5000, C=1.0),
    "random_forest_shallow": RandomForestClassifier(n_estimators=50, max_depth=3, random_state=42),
    "random_forest_deep": RandomForestClassifier(n_estimators=200, max_depth=None, random_state=42),
}

# ---------------------------------------------------------
# 6. Train and track each model
# ---------------------------------------------------------
results = []

for model_name, model in models.items():
    print("\n" + "=" * 60)
    print("Training:", model_name)
    print("=" * 60)

    with mlflow.start_run(run_name=model_name):
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average="macro", zero_division=0)
        recall = recall_score(y_test, y_pred, average="macro", zero_division=0)
        f1 = f1_score(y_test, y_pred, average="macro", zero_division=0)

        # Parameters
        mlflow.log_param("model_type", model_name)
        if model_name == "logistic_regression":
            mlflow.log_param("max_iter", model.max_iter)
            mlflow.log_param("C", model.C)
        else:
            mlflow.log_param("n_estimators", model.n_estimators)
            mlflow.log_param("max_depth", model.max_depth)

        # Metrics
        mlflow.log_metric("accuracy", accuracy)
        mlflow.log_metric("precision_macro", precision)
        mlflow.log_metric("recall_macro", recall)
        mlflow.log_metric("f1_macro", f1)

        # Confusion matrix artifact
        cm = confusion_matrix(y_test, y_pred)
        disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=label_encoder.classes_)
        disp.plot()
        plt.title(f"Confusion Matrix - {model_name}")
        plt.tight_layout()
        cm_filename = f"confusion_matrix_{model_name}.png"
        plt.savefig(cm_filename)
        plt.close()
        mlflow.log_artifact(cm_filename)

        # Model artifact
        mlflow.sklearn.log_model(model, artifact_path="model")

        results.append({
            "run_id": mlflow.active_run().info.run_id,
            "model": model_name,
            "accuracy": accuracy,
            "precision_macro": precision,
            "recall_macro": recall,
            "f1_macro": f1,
        })
        print(f"Accuracy : {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall   : {recall:.4f}")
        print(f"F1 Score : {f1:.4f}")

# ---------------------------------------------------------
# 7. Compare models
# ---------------------------------------------------------
results_df = pd.DataFrame(results)
print("\n" + "=" * 60)
print("MODEL COMPARISON")
print("=" * 60)
print(results_df.to_string(index=False))

best_model = results_df.loc[results_df["f1_macro"].idxmax()]
print("\nBest model based on F1 score:")
print(best_model)
