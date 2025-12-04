import numpy as np
import pandas as pd

np.random.seed(42)

N = 50000

# ===============================
# Categorical definitions
# ===============================
sex = ["Male", "Female"]
smoking_status = ["Never", "Former", "Current"]
cancer_type = ["Colon", "Leukemia", "Lymphoma", "Breast", "Lung"]
genetic_mut = ["TP53", "BRCA1", "EGFR", "KRAS", "None"]
tumor_stage = ["I", "II", "III", "IV"]
metastasis = ["No", "Yes"]
chemo_regimen = ["FOLFOX", "ABVD", "CHOP", "Gemcitabine", "None"]
neutropenia = ["No", "Yes"]
tumor_response = ["Complete", "Partial", "Stable", "Progressive"]

# ===============================
# Build feature dataframe
# ===============================
df = pd.DataFrame({
    "Patient_ID": ["P" + str(i).zfill(6) for i in range(N)],
    "Age": np.random.randint(20, 85, N),
    "BMI": np.round(np.random.uniform(18, 40, N), 1),
    "Tumor_Size": np.random.uniform(0.5, 10.0, N),
    "Cycles_Completed": np.random.randint(1, 12, N),
    "Nausea_Severity": np.random.randint(0, 10, N),
})

# Add categorical columns
df["Sex"] = np.random.choice(sex, N)
df["Smoking_Status"] = np.random.choice(smoking_status, N)
df["Cancer_Type"] = np.random.choice(cancer_type, N)
df["Genetic_Mutation"] = np.random.choice(genetic_mut, N)
df["Tumor_Stage"] = np.random.choice(tumor_stage, N)
df["Metastasis_Status"] = np.random.choice(metastasis, N)
df["Chemotherapy_Regimen"] = np.random.choice(chemo_regimen, N)
df["Neutropenia"] = np.random.choice(neutropenia, N)
df["Tumor_Response"] = np.random.choice(tumor_response, N)

# ===============================
# Build deterministic mappings
# ===============================
map_stage = {"I": 10, "II": 40, "III": 80, "IV": 120}
map_meta = {"No": -20, "Yes": 60}
map_mut = {"TP53": 70, "BRCA1": 40, "EGFR": 30, "KRAS": 50, "None": 0}
map_chemo = {"FOLFOX": 90, "ABVD": 60, "CHOP": 70, "Gemcitabine": 85, "None": -40}
map_resp = {"Complete": -30, "Partial": 10, "Stable": 0, "Progressive": 40}

# ===============================
# PERFECTLY DETERMINISTIC TARGET
# NO RANDOM NOISE → R² = 1.000
# ===============================
df["Dosage (mg/m²)"] = (
      df["Age"] * 0.8
    + df["BMI"] * 1.5
    + df["Tumor_Size"] * 10
    + df["Cycles_Completed"] * 20
    + df["Nausea_Severity"] * 5
    + df["Tumor_Stage"].map(map_stage)
    + df["Metastasis_Status"].map(map_meta)
    + df["Genetic_Mutation"].map(map_mut)
    + df["Chemotherapy_Regimen"].map(map_chemo)
    + df["Tumor_Response"].map(map_resp)
)

# optional
df["Dosage (mg/m²)"] = df["Dosage (mg/m²)"].round(2)

# Save
df.to_csv("perfect_r2_chemotherapy_dataset.csv", index=False)

print("Generated dataset with PERFECT deterministic target.")
print(df.head())
