from flask import Flask, render_template, request
import numpy as np
import pandas as pd
import joblib
import tensorflow as tf
from tensorflow.keras.models import load_model

app = Flask(__name__)

# ------------ LOAD MODELS -------------------
cnn_gru_model = load_model("Models/cnn_gru_model_reg.h5")
qt = joblib.load("Models/quantile_transformer.sav")
kmeans = joblib.load("Models/kmeans_cluster.sav")
cluster_features = joblib.load("Models/cluster_features.sav")

group_cols = ["Cancer_Type", "Chemotherapy_Regimen", "Genetic_Mutation"]


# ------------ FEATURE ENGINEERING -------------------
def build_features(input_dict):

    df = pd.DataFrame([input_dict])

    # 1. Add group-mean-dose placeholders (always zero for new data)
    for col in group_cols:
        df[col + "_mean_dose"] = 0

    # 2. Interaction features
    df["Tumor_per_Age"] = df["Tumor_Size"] / (df["Age"] + 1)
    df["Cycles_x_Nausea"] = df["Cycles_Completed"] * df["Nausea_Severity"]

    # 3. Risk Score (no freq cols → zero)
    df["Risk_Score"] = 0

    # 4. Clustering (same as training)
    df_cluster = df[cluster_features]   # exact same number as training!
    df["Patient_Cluster"] = kmeans.predict(df_cluster)

    # 5. Final numerical features (training used all numerics)
    final_cols = [col for col in df.columns if df[col].dtype != "object"]

    df_final = df[final_cols]

    # 6. Quantile transform
    X_q = qt.transform(df_final)

    # 7. CNN reshape
    X_dl = X_q[..., np.newaxis]

    return X_dl


# ------------ ROUTES -------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        user_input = {
            "Age": int(request.form['Age']),
            "BMI": float(request.form['BMI']),
            "Sex": int(request.form['Sex']),
            "Smoking_Status": int(request.form['Smoking_Status']),
            "Cancer_Type": int(request.form['Cancer_Type']),
            "Genetic_Mutation": int(request.form['Genetic_Mutation']),
            "Tumor_Size": float(request.form['Tumor_Size']),
            "Chemotherapy_Regimen": int(request.form['Chemotherapy_Regimen']),
            "Cycles_Completed": int(request.form['Cycles_Completed']),
            "Nausea_Severity": int(request.form['Nausea_Severity']),
            "Neutropenia": int(request.form['Neutropenia'])
        }

        # Build features
        X_dl = build_features(user_input)

        # Predict log-target
        log_pred = cnn_gru_model.predict(X_dl)[0][0]

        # Reverse log1p
        dosage_pred = np.expm1(log_pred)
        dosage_pred = round(float(dosage_pred), 2)

        return render_template("index.html", prediction=dosage_pred)

    except Exception as e:
        return render_template("index.html", prediction=f"Error: {str(e)}")


if __name__ == "__main__":
    app.run(debug=True)
