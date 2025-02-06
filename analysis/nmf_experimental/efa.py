import pandas as pd
import numpy as np
import altair as alt
from factor_analyzer.factor_analyzer import FactorAnalyzer
import random
alt.data_transformers.disable_max_rows()
import torch

rng = np.random.default_rng()
gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                 "origStudy", "origStudy_taskCategorization",
                                 "graphType", "math_sum", "recruitmentPlatform"]
                                ].dropna()
gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
df = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()

def factor_analysis_loadings(df, n_factors):
    """Factor analysis, BIC, Chi-square, and Degrees of Freedom computation"""
    # Perform factor analysis
    fa = FactorAnalyzer(n_factors=n_factors, rotation='oblimin', method='ml')
    fa.fit(df)

    # Get dimensions of the dataset
    n_obs, n_features = df.shape

    # Compute the log-likelihood of the fitted model
    log_likelihood_fitted = fa.log_likelihood_

    # Number of estimated parameters in the model
    n_params = (n_factors * n_features) + n_features

    # BIC computation
    bic = n_params * np.log(n_obs) - 2 * log_likelihood_fitted

    # Compute the log-likelihood of the saturated model (based on the covariance matrix)
    covariance_matrix = np.cov(df, rowvar=False)
    det_cov = np.linalg.det(covariance_matrix)

    # Ensure the determinant is positive for log calculation
    if det_cov <= 0:
        raise ValueError("Covariance matrix determinant is non-positive, cannot compute log-likelihood for the saturated model.")

    # Log-likelihood of the saturated model
    # ((n.obs-1) -(2 * n + 5)/6 -(2*nfactors)/3)
    # log_likelihood_saturated = -0.5 * n_obs * (np.log(det_cov) + n_features * (1 + np.log(2 * np.pi)))
    # log_likelihood_saturated = (n_obs-1) - (2 * n + 5)/6 - (2*n_features)/3

    # Compute the chi-square goodness-of-fit statistic
    # chi_square_statistic = 2 * (log_likelihood_fitted * log_likelihood_saturated )
    chi_square_statistic = log_likelihood_fitted * ((n_obs - 1) - (2 * n_features + 5) / 6 - (2 * n_factors) / 3)

    # Compute degrees of freedom for the model
    # df = unique elements in covariance matrix - (factor loadings + unique variances)
    # df = 1887 
    # df = (n_features * (n_features + 1) / 2) - (n_features * n_factors) 
    dof = n_features * (n_features-1)/2 - n_features * n_factors + (n_factors *(n_factors-1)/2)

    # Calculate the final adjusted chi-square statistic
    bic = chi_square_statistic - (dof * np.log(n_obs))

    return torch.tensor(fa.loadings_), bic


# k = 4
n, p = 1135, 66
assert n == analysis_df["gameID"].nunique()
assert p == analysis_df["gcbID"].nunique()

def replace_response_at_question_level(df_original, n=n, n_questions=66, num_questions_changed=11, k=4):
    # X = df.copy()
    # loadings_arr, bic = factor_analysis_loadings(X, k)
    # loadings = torch.tensor(loadings_arr)

    assert df_original.shape == (n, n_questions)
    
    df = df_original.copy()
    response_replacement = np.mean(df, axis=0)
    assert response_replacement.shape == (n_questions,)

    for p in range(n):
        random_q_array = rng.choice(np.arange(n_questions), size=num_questions_changed, replace=False)
        for random_q_idx in random_q_array:
            mean_answer = response_replacement[random_q_idx]
            df[p][random_q_idx] = mean_answer

    return df

def replace_response_randomly(df_original, n=n, n_questions=66, num_questions_changed=11):
    assert df_original.shape == (n, n_questions)
    df = df_original.copy()
    
    
    for p in range(n):
        random_q_array = rng.choice(np.arange(n_questions), size=num_questions_changed, replace=False)
        
        for random_q_idx in random_q_array:
            random_answer = rng.choice([0, 1])
            df[p][random_q_idx] = random_answer

    return df


mean_replaced_value_means = []
mean_replaced_value_stds = []
min_factors = []

# replace_questions = 66
replace_questions = 66
for num_questions_changed in range(replace_questions):
    l2_norm_arr = []
    num_iterations = 10
    # for _ in range(num_iterations):
    bic_arr = []
    for k in range(1, 7):
        # replacing one question for each participant with mean score
        modified_X = replace_response_at_question_level(df, num_questions_changed=num_questions_changed)
        modified_mean_loadings, bic = factor_analysis_loadings(modified_X, k)
        bic_arr.append(bic)
        # l2_norm = torch.norm(loadings - modified_mean_loadings, p=2)
        # l2_norm_arr.append(l2_norm)
    
    best_num_factors = np.argmin(bic_arr) + 1
    # print(bic_arr, best_num_factors)
    min_factors.append(best_num_factors)

    # mean = torch.tensor(l2_norm_arr).mean()
    # std = torch.tensor(l2_norm_arr).std()
    # mean_replaced_value_means.append(mean)
    # mean_replaced_value_stds.append(std)
    # print(num_questions_changed)

chart_df = pd.DataFrame({
    "min_factors": min_factors,
    "questions_replaced": [i+1 for i in range(len(min_factors))]
})

line_chart = alt.Chart(chart_df).mark_line().encode(
    x=alt.X('questions_replaced:Q', title='Number of Questions Substituted'),
    y=alt.Y('min_factors:Q', title="Number of Factors which minimize the BIC"),
    # color=alt.Color('type:N', title='Substitution Type')
)
line_chart = line_chart.properties(
    title='Min. Factors for Mean substitution'
).save("mean_sub1.pdf")