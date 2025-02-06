import numpy as np
from sklearn.impute import SimpleImputer, KNNImputer 
from sklearn.linear_model import BayesianRidge, LogisticRegression
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer

np.random.seed(42)

# 1) Generate random binary data
# n, i = 100, 20
# X_original = np.random.randint(0, 2, size=(n, i))

import pandas as pd
def get_gcb_matrix():
    gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
    analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                     "origStudy", "origStudy_taskCategorization",
                                     "graphType", "math_sum", "recruitmentPlatform"]
                                    ].dropna()
    gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
    data = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()
    return data

def generate_random_mask(n, m, K):
    if K > m:
        raise ValueError("K cannot be greater than the number of columns (m).")
    
    matrix = np.zeros((n, m), dtype=int)
    
    for i in range(n):
        ones_positions = np.random.choice(m, K, replace=False)  # Select K unique indices
        matrix[i, ones_positions] = 1  # Place 1s at these indices

    return matrix.astype(bool)

X_original = get_gcb_matrix()
n, m = X_original.shape

mask = generate_random_mask(n, m, 55)

X_missing = X_original.astype(float).copy()
X_missing[mask] = np.nan


# 2) Remove 80% of the data (make them NaN)
# mask = np.random.rand(n, i) < 0.8
# X_missing = X_original.astype(float).copy()
# X_missing[mask] = np.nan

# 3) Define an evaluation function
def evaluate_imputation(X_true, X_imputed, X_missing, method_name):
    X_imp_rounded = np.rint(X_imputed).astype(int)
    l2_dist = np.linalg.norm(X_true - X_imp_rounded)
    missing_mask = np.isnan(X_missing)
    n_missing = np.sum(missing_mask)
    if n_missing == 0:
        accuracy = None
    else:
        correct = (X_true[missing_mask] == X_imp_rounded[missing_mask]).sum()
        accuracy = correct / n_missing
    print(f"{method_name:25s} | L2 distance: {l2_dist:.2f} | Missing Accuracy: {accuracy:.2%}")
    return l2_dist, accuracy

# 4) Simple Imputation
simple_zero = SimpleImputer(strategy='constant', fill_value=0)
X_zero = simple_zero.fit_transform(X_missing)
evaluate_imputation(X_original, X_zero, X_missing, "SimpleImputer_Zero")

simple_mean = SimpleImputer(strategy='mean')
X_mean = simple_mean.fit_transform(X_missing)
evaluate_imputation(X_original, X_mean, X_missing, "SimpleImputer_Mean")

# 5) KNN Imputer
knn_imputer = KNNImputer(n_neighbors=5, weights='uniform')
X_knn = knn_imputer.fit_transform(X_missing)
evaluate_imputation(X_original, X_knn, X_missing, "KNNImputer")

# 6) IterativeImputer (BayesianRidge)
iter_imputer_bayes = IterativeImputer(estimator=BayesianRidge(),
                                      max_iter=1000,
                                      random_state=42)
X_bayes = iter_imputer_bayes.fit_transform(X_missing)
evaluate_imputation(X_original, X_bayes, X_missing, "IterativeImputer_Bayes")

# 7) IterativeImputer (LogisticRegression) - if supported
try:
    iter_imputer_logreg = IterativeImputer(
        estimator=LogisticRegression(solver='lbfgs', max_iter=5000),
        max_iter=1000,
        random_state=42
    )
    X_logreg = iter_imputer_logreg.fit_transform(X_missing)
    evaluate_imputation(X_original, X_logreg, X_missing, "IterativeImputer_LogReg")
except Exception as e:
    print("IterativeImputer_LogReg failed:", e)
