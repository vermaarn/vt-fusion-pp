import numpy as np
from sklearn.decomposition import NMF
import pandas as pd
import altair as alt
from auto_substituion import replace_response_at_question_level

# Load the dataset
gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                 "origStudy", "origStudy_taskCategorization",
                                 "graphType", "math_sum", "recruitmentPlatform"]
                                ].dropna()
gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
df = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()

# Iterative NMF Imputation Function
def iterative_nmf_imputation(data, n_components=4, max_iter=100, tol=1e-4, verbose=False):
    # Initialize missing values with column means
    nan_mask = np.isnan(data)
    imputed_data = np.copy(data)
    imputed_data[nan_mask] = np.nanmean(data, axis=0)[np.where(nan_mask)[1]]

    for iteration in range(max_iter):
        # Apply NMF
        nmf_model = NMF(n_components=n_components, init='random', random_state=42, max_iter=1000)
        W = nmf_model.fit_transform(imputed_data)
        H = nmf_model.components_

        # Reconstruct the data
        reconstructed_data = np.dot(W, H)

        # Update the missing values with the reconstructed data
        imputed_data_old = np.copy(imputed_data)
        imputed_data[nan_mask] = reconstructed_data[nan_mask]

        # Check convergence by measuring change in imputed values
        change = np.linalg.norm(imputed_data - imputed_data_old)
        if verbose:
            print(f"Iteration {iteration + 1}, change in imputed values: {change}")

        if change < tol:
            if verbose:
                print(f"Converged after {iteration + 1} iterations.")
            break

    return imputed_data, W, H

# Modify the nnmf_loadings function to use the new iterative imputation function
def nnmf_loadings_iterative(df, k=4, verbose=False):
    # Impute missing values using iterative NMF
    imputed_data, W, H = iterative_nmf_imputation(df, n_components=k, verbose=verbose)
    
    if verbose:
        print("\nImputed Data Matrix:")
        print(imputed_data)
    
    return H, W, imputed_data

# Modify the make_heatmap function accordingly
def make_heatmap(df, dict=None, order=None, columns=['Factor 1', 'Factor 2', 'Factor 3', 'Factor 4']):
    loadings, W, reconstructed_data = nnmf_loadings_iterative(df, 4)
    data = pd.DataFrame(loadings.T, columns=columns)

    data_melted = data.reset_index().melt(id_vars=['index'], var_name='Column', value_name='Value')
    if dict:
        data_melted = data_melted.replace(dict)

    heatmap = alt.Chart(data_melted).mark_rect().encode(
        x='Column:N',
        y=alt.Y('index:O', sort=order, axis=None),
        color=alt.Color('sum(Value):Q', scale=alt.Scale(scheme="greys"))
    ).properties(
        height=300
    )

    return heatmap

# Generate heatmaps with imputation across varying numbers of changes
alt.hconcat(
    *[
        make_heatmap(pd.DataFrame(replace_response_at_question_level(df, num_questions_changed=i))).properties(title=f"{i}") 
        for i in [0, 10, 20, 30, 40, 50, 60]
    ]
).resolve_scale(
    y='shared'
).properties(title="Mean Substitution Factor Loadings Across Varying Numbers of Item Imputations").save("./nmf_matrix/iterated_mean_sub.pdf")
