import numpy as np
from sklearn.decomposition import NMF
import pandas as pd
import altair as alt
from auto_substituion import replace_response_at_question_level, replace_response_at_question_level_nan

# Load the dataset and pivot to prepare the data matrix
# gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
# analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
#                                  "origStudy", "origStudy_taskCategorization",
#                                  "graphType", "math_sum", "recruitmentPlatform"]
#                                 ].dropna()
# gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
# df = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()


def fraction_of_variance_unexplained(X_true, X_reconstructed):
    mask = ~np.isnan(X_true)
    numerator = np.sum((X_true[mask] - X_reconstructed[mask]) ** 2)
    denominator = np.sum((X_true[mask] - np.nanmean(X_true[mask])) ** 2) # nanmean => arithmetic mean along the specified axis
    
    return numerator / denominator


# https://amirhkhalilian.github.io/blog/MaskedNMF/
def masked_nmf(V, mask, rank, max_iter=1000, tol=1e-5, epsilon=1e-10):
    """
    Perform Masked Binary Non-negative Matrix Factorization (NMF) on binary matrix V.
    
    Parameters:
    - V: The input binary matrix (values 0 or 1).
    - mask: The binary mask matrix (same size as V).
    - rank: The rank of the factorization.
    - max_iter: The maximum number of iterations.
    - tol: Tolerance for stopping criterion.
    - epsilon: A small constant to avoid division by zero.
    
    Returns:
    - W: The factor matrix W.
    - H: The factor matrix H.
    """
    
    # Initialize W and H with random non-negative values
    np.random.seed(0)
    W = np.abs(np.random.rand(V.shape[0], rank))
    H = np.abs(np.random.rand(rank, V.shape[1]))
    
    # Precompute the masked V
    masked_V = mask * V

    for iteration in range(max_iter):
        # Compute the current approximation of V
        WH = np.dot(W, H)
        
        # Update H using binary cross-entropy-like update
        WH_masked = mask * WH
        numerator_H = np.dot(W.T, masked_V / (WH_masked + epsilon))
        denominator_H = np.dot(W.T, mask) + epsilon
        H = H * (numerator_H / denominator_H)
        
        # Update W using binary cross-entropy-like update
        WH = np.dot(W, H)
        WH_masked = mask * WH
        numerator_W = np.dot(masked_V / (WH_masked + epsilon), H.T)
        denominator_W = np.dot(mask, H.T) + epsilon
        W = W * (numerator_W / denominator_W)
        
        # Check for convergence (binary cross-entropy loss)
        if iteration % 10 == 0 or iteration == max_iter - 1:
            # Binary cross-entropy loss for masked elements
            loss = -np.sum(mask * (V * np.log(WH + epsilon) + (1 - V) * np.log(1 - WH + epsilon)))
            # print(f"Iteration {iteration + 1}/{max_iter}, Loss: {loss}")
            
            if loss < tol:
                # print("Converged.")
                break

    return W, H


def make_heatmap(data, title="", dict=None, order=None):
    # Use the masked NMF function to get the loadings and reconstructed data
    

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

# Preparing the mask and replacing NaN values
# mask = ~np.isnan(df)  # Mask with 1 for observed, 0 for missing
# df[np.isnan(df)] = 0  # Replace NaNs with zeros for the computation

def find_rmse_over_mask(df, reconstructed_df, mask_transformed): 
    diff = (df - reconstructed_df) * mask_transformed  # only keep values in mask
    squared_error = np.square(diff)
    mse = np.sum(squared_error) / np.sum(mask_transformed)  # mean over observed entries
    rmse = np.sqrt(mse)
    return rmse

def compute_fvu_for_rank(df, transformed_df, mask_transformed, i, rank):
    W, H = masked_nmf(transformed_df, mask_transformed, max_iter=10000, rank=rank)
    reconstructed_df = np.dot(W, H)

    fvu = fraction_of_variance_unexplained(df, reconstructed_df)
    observed_rmse = find_rmse_over_mask(df, reconstructed_df, mask_transformed)
    unobserved_rmse = find_rmse_over_mask(df, reconstructed_df, 1 - mask_transformed)
    
    # Frobenius norm (sum of squared errors)
    reconstruction_error = np.linalg.norm(df - reconstructed_df, 'fro')
    variance_explained_ratio = 1 - ((reconstruction_error ** 2) / (np.linalg.norm(df, 'fro') ** 2))
    
    chart_dict = {'fvu': unobserved_rmse, 'imputations': i, 'rank': rank}

    if chart_dict['fvu'] > 1:
        print('gto')
        chart_dict['fvu'] = 1

    print(f"fvu: {fvu}, rank: {rank}, imp: {i}")

    return chart_dict

def measure_fvus():
    gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
    analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                     "origStudy", "origStudy_taskCategorization",
                                     "graphType", "math_sum", "recruitmentPlatform"]
                                    ].dropna()
    gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
    df = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()

    heatmaps = []
    fvus = []

    for _ in range(2):
        # Generating the heatmap with the transformed data
        #1,10,20,30,40,50
        for i in [20, 30, 40,]: #[1, 10, 20, 30, 40, 50, 60]:  #[1, 10, 20, 30, 40, 50, 60] ,60
            transformed_df, nan_sub_df = replace_response_at_question_level_nan(df, num_questions_changed=i)
            mask_transformed = ~np.isnan(nan_sub_df)
            # transformed_df = pd.DataFrame(transformed_df)
            # mask_transformed = ~np.isnan(transformed_df.to_numpy()) # Find Mask
            # transformed_df = transformed_df  # increase all values by 1 so incorrect is 1, correct is 2, 
            # transformed_df = transformed_df.fillna(2)  # Replace NaNs with zeros so unknown is 0

            for rank in list(range(3, 7)):
                stats_dict = compute_fvu_for_rank(df, transformed_df, mask_transformed, i, rank)
                fvus.append(stats_dict)

                # W, H = masked_nmf(transformed_df, mask_transformed, max_iter=10000,rank=rank)
                # reconstructed_df = np.dot(W, H)
                # # fvu = fraction_of_variance_unexplained(df, reconstructed_df)
                # fvu = np.linalg.norm(df - reconstructed_df, 'fro')

                # if fvu > 10:
                #     pass
                # fvus.append({'fvu': fvu, 'imputations': i, 'rank': rank})
                

                # data = pd.DataFrame(np.flip(H.T, axis=1), columns=[j+1 for j in range(rank)])
                # heatmap = make_heatmap(data).properties(title=f"Heatmap ({i} imputations, {rank} factors)")
                # heatmap.save(f"./nmf_individual_matrix/masked_mean_sub_i{i}_f{rank}.pdf")
                # heatmaps.append(heatmap)
    return fvus, heatmaps


def make_lineplot_imputations(fvus):
    lineplot = alt.Chart(fvus).mark_line().encode(
        x=alt.X('imputations:N', title="Data Imputations"),
        y=alt.Y('fvu:Q', title="Fraction of Variance Unexplained")
    )
    scatterplot = alt.Chart(fvus).mark_circle().encode(
        x=alt.X('imputations:N', title="Data Imputations"),
        y=alt.Y('fvu:Q', title="Fraction of Variance Unexplained")
    )

    return lineplot #+ scatterplot


def make_lineplot_ranks(fvus):

    plots = []
    for imputation in [1,10,20,30,40,50,60]:
        df = fvus[fvus['imputations'] == imputation].copy()
        df['fvu_lower'] = df['fvu'] - df['fvu_std']
        df['fvu_upper'] = df['fvu'] + df['fvu_std']

        lineplot = alt.Chart(df).mark_line().encode(
            x=alt.X('rank:N', title="Factors"),
            y=alt.Y('fvu:Q', title="Fraction of Variance Unexplained"),
        )
        scatterplot = alt.Chart(df).mark_circle().encode(
            x=alt.X('rank:N', title="Factors"),
            y=alt.Y('fvu:Q', title="Fraction of Variance Unexplained"),
        )

        error_band = alt.Chart(df).mark_area(opacity=0.3).encode(
            x=alt.X('rank:N', title="Factors"),
            y=alt.Y('fvu_lower:Q'),
            y2=alt.Y2('fvu_upper:Q')
        )

        plot = (lineplot+scatterplot+error_band).properties(title=f"{imputation} Item Imputations")

        plots.append(plot)

    return alt.hconcat(*plots) #+ scatterplot


# alt.hconcat(
#     *heatmaps
# ).resolve_scale(
#     y='shared'
# ).properties(title="Mean Substitution Factor Loadings Across Varying Numbers of Item Imputations").save("./nmf_matrix/masked_mean_sub.pdf")


# fvu_df.to_csv("./nmf_matrix/fvu_df.csv")
# fvu_df = pd.read_csv("./nmf_matrix/fvu_df.csv")
# fvu_df = fvu_df[
#     (fvu_df['fvu'] < 20)
#     # & ()
# ]



fvus, heatmaps = measure_fvus()
fvu_df = pd.DataFrame(fvus)
fvus_agg = fvu_df.groupby(['imputations', 'rank']).agg(
    fvu=('fvu', 'median'), 
    fvu_std=('fvu', 'std')  
).reset_index()
# fvus_agg = fvus_agg[
#     (fvus_agg['fvu'] < 2) &
#     (fvus_agg['fvu_std'] < 2)
# ]

make_lineplot_ranks(fvus_agg).save("./nmf_matrix/binary_metric.pdf")