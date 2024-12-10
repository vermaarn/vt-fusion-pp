import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics.pairwise import cosine_similarity
from joblib import Parallel, delayed
import altair as alt
alt.data_transformers.disable_max_rows()
from factor_analyzer.factor_analyzer import FactorAnalyzer

rng = np.random.default_rng()
gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                 "origStudy", "origStudy_taskCategorization",
                                 "graphType", "math_sum", "recruitmentPlatform"]
                                ].dropna()
gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
df_gcb = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()



# Set the random seed
np.random.seed(42)

# Define helper functions
def add_nans(df, PARTITIONS):
    items = list(range(0, 66)) 
    rng.shuffle(items)
    item_paritions = [items[i::PARTITIONS] for i in range(PARTITIONS)]
    df_imputed = df.copy()
    
    ip_idx = 0
    for participant_row in range(df_imputed.shape[0]):
        nan_indicies = np.delete(items, item_paritions[ip_idx % PARTITIONS])
        df_imputed[participant_row][nan_indicies] = np.nan
        ip_idx += 1
    
    return df_imputed

def get_factor_loadings(df, n_factors=4):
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

    return np.array(fa.loadings_), bic

def calculate_similarity_metrics(original, modified):
    cosine_sim = cosine_similarity(original.reshape(1, -1), modified.reshape(1, -1))[0][0]
    # mae = np.mean(np.abs(original - modified))
    l2_norm = np.linalg.norm(original - modified)
    return cosine_sim, l2_norm # mae

# Function to process a single iteration
def process_iteration(missing_percent, rng, M, n_factors, PARTITIONS):
    participants = list(range(0, M.shape[0]))
    rng.shuffle(participants)
    participants_to_keep = int(len(participants) * (1 - (missing_percent / 100)))
    participant_removed_indices = participants[:participants_to_keep]
    M_missing = M[participant_removed_indices]
    M_missing = add_nans(M_missing, PARTITIONS)

    # Impute missing data
    imputer = SimpleImputer(strategy='mean')
    M_imputed = imputer.fit_transform(M_missing)

    # Original and recalculated factor loadings
    original_loadings, original_bic = get_factor_loadings(M, n_factors)
    recalculated_loadings, recalc_bic = get_factor_loadings(M_imputed, n_factors)

    # Flatten for comparison
    original_flatten = original_loadings.flatten()
    recalculated_flatten = recalculated_loadings.flatten()

    # Compute metrics
    cosine_sim, mae = calculate_similarity_metrics(original_flatten, recalculated_flatten)
    return {'Participants': M_imputed.shape[0], 'Cosine_Similarity': cosine_sim, 'MAE': mae, 'recalc_bic': recalc_bic}

# Main function for parallel execution
def main():
    N, P = df_gcb.T.shape
    M = df_gcb.copy()

    n_factors = 4
    PARTITIONS = 4
    rng = np.random.default_rng(42)

    # Define the ranges and parameters for parallelization
    missing_percents = list(range(0, 80, 11))
    n_repeats = 100

    # Prepare all tasks
    tasks = [(missing_percent, rng, M, n_factors, PARTITIONS) for missing_percent in missing_percents for _ in range(n_repeats)]

    # Use Joblib for parallelization
    results = Parallel(n_jobs=-1)(delayed(process_iteration)(*task) for task in tasks)

    # Convert results to a DataFrame
    df_results = pd.DataFrame(results)

    # Average metrics for each level of missing data
    df_agg = df_results.groupby('Participants').mean().reset_index()
    return df_agg

# Run the main function
df_aggregated = main()
chart = alt.Chart(df_aggregated).mark_line(point=True).encode(
    x=alt.X('Participants:Q', title='# of Participants'),
    y=alt.Y('Cosine_Similarity:Q', title='Cosine Sim'),
).properties(
    title='Cosine_Similarity for Factor Loadings vs Participants Included'
)

chart2 = alt.Chart(df_aggregated).mark_line(point=True).encode(
    x=alt.X('Participants:Q', title='# of Participants'),
    y=alt.Y('MAE:Q', title='Cosine Sim'),
).properties(
    title='L2 norm for Factor Loadings vs Participants Included'
)

alt.hconcat(chart, chart2).save("./chart.pdf")