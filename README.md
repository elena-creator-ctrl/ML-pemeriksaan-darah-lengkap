# 🩸 Anemia Types Classification Using Machine Learning

A Machine Learning project for classifying blood disorders based on Complete Blood Count (CBC) parameters.

## 📌 Project Overview

This project explores the application of Machine Learning algorithms to classify anemia types and other blood-related conditions using Complete Blood Count (CBC) laboratory data.

The project compares several classification algorithms and applies hyperparameter tuning to identify the best-performing model based on macro-F1 score.

This project was developed for academic purposes as part of a Medical Data Machine Learning course.

**Note:** This project is for educational and research purposes only. It is not a medical diagnostic tool.

## 🎯 Objectives

- Analyze Complete Blood Count (CBC) data.
- Perform data cleaning and preprocessing.
- Explore different Machine Learning classification algorithms.
- Compare model performance using cross-validation.
- Optimize model hyperparameters.
- Evaluate classification performance using appropriate metrics.
- Explore feature importance and potential data leakage.

## 📊 Dataset

**Dataset:** Anemia Types Classification  
**Source:** [Kaggle – Anemia Types Classification](https://www.kaggle.com/datasets/ehababoelnaga/anemia-types-classification)

The dataset contains 1,281 records and 15 columns, consisting of 14 CBC features and one target variable (`Diagnosis`).

### CBC Features

| Feature | Description |
|---|---|
| WBC | White Blood Cell |
| LYMp | Lymphocyte Percentage |
| NEUTp | Neutrophil Percentage |
| LYMn | Lymphocyte Count |
| NEUTn | Neutrophil Count |
| RBC | Red Blood Cell |
| HGB | Hemoglobin |
| HCT | Hematocrit |
| MCV | Mean Corpuscular Volume |
| MCH | Mean Corpuscular Hemoglobin |
| MCHC | Mean Corpuscular Hemoglobin Concentration |
| PLT | Platelet Count |
| PDW | Platelet Distribution Width |
| PCT | Plateletcrit |

### Target Classes

The target variable is `Diagnosis`, which contains nine categories:

1. Healthy
2. Iron deficiency anemia
3. Macrocytic anemia
4. Normocytic hypochromic anemia
5. Normocytic normochromic anemia
6. Other microcytic anemia
7. Thrombocytopenia
8. Leukemia
9. Leukemia with thrombocytopenia

## ⚙️ Methodology

### 1. Data Preprocessing
- Load and inspect the dataset.
- Check missing values and duplicate records.
- Remove duplicate rows.
- Handle rare classes based on minimum sample count.
- Separate numerical features and target labels.

### 2. Exploratory Data Analysis (EDA)
- Analyze feature distributions.
- Examine diagnosis class distribution.
- Explore relationships between CBC parameters.

### 3. Data Splitting
- Training set: 80%
- Testing set: 20%
- Stratified train-test splitting.
- Stratified K-Fold cross-validation.

### 4. Machine Learning Models

The following algorithms are evaluated:

- Decision Tree
- Logistic Regression
- Random Forest
- LightGBM (optional)

### 5. Hyperparameter Tuning

RandomizedSearchCV is used to optimize the selected model based on macro-F1 score.

### 6. Model Evaluation

The evaluation includes:

- Accuracy
- Macro-F1 Score
- Macro Recall
- Classification Report
- Confusion Matrix

### 7. Model Interpretability

Additional analysis includes:

- Permutation Feature Importance
- SHAP (optional)
- Decision Tree interpretation
- Feature removal experiments

## 🛠️ Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Scikit-learn
- LightGBM (optional)
- SHAP (optional)
- Joblib
- Jupyter Notebook

## 📁 Repository Structure

```text
ML-pemeriksaan-darah-lengkap/
│
├── README.md
├── requirements.txt
│
├── notebook/
│   └── anemia_classification.ipynb
│
└── dataset/
    └── diagnosed_cbc_data_v4.csv
```

## 🚀 Installation and Usage

### 1. Clone the repository

```bash
git clone https://github.com/elena-creator-ctrl/ML-pemeriksaan-darah-lengkap.git
```

### 2. Navigate to the project directory

```bash
cd ML-pemeriksaan-darah-lengkap
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the notebook

Open the notebook using Jupyter Notebook or JupyterLab.

```bash
jupyter notebook
```

Run the cells sequentially to perform data preprocessing, model training, hyperparameter tuning, and evaluation.

## ⚠️ Limitations

- The dataset is relatively small and may not represent the broader population.
- Rare diagnosis categories have limited samples.
- The dataset labels may be derived from CBC-based rules, creating potential label leakage.
- High model performance does not necessarily indicate real-world clinical reliability.
- Further validation using independent clinical datasets is required.

## 📚 References

- Dataset: [Anemia Types Classification – Kaggle](https://www.kaggle.com/datasets/ehababoelnaga/anemia-types-classification)
- Notebook Reference: [Kaggle Notebook](https://www.kaggle.com/code/syalfaa/notebook38643667a3)

---

**Disclaimer:** This project is intended solely for educational and research purposes. Predictions must not be used as a substitute for professional medical diagnosis or clinical decision-making.
