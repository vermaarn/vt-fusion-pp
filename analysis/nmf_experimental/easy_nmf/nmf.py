import numpy as np
from sklearn.decomposition import NMF
import pandas as pd
import altair as alt
import nimfa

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
    """
    Create a n x m matrix and replace K values with 1s
    """
    if K > m:
        raise ValueError("K cannot be greater than the number of columns (m).")
    
    matrix = np.zeros((n, m), dtype=int)
    
    for i in range(n):
        ones_positions = np.random.choice(m, K, replace=False)  # Select K unique indices
        matrix[i, ones_positions] = 1  # Place 1s at these indices

    return matrix

def get_error_matrix():
    data = pd.read_csv("/Users/arnav/Desktop/vt-fusion/analysis/data_processing/participant_responses.csv")
    data = data[['is_correct', 'question_image', 'participant_id']]

    # create matrix with N rows and I columns (# of items)
    data = data.pivot(index="participant_id", columns="question_image", values="is_correct").to_numpy()

    return data


def fill_nan_values_average(X_orignal):
    X = X_orignal.copy()
    col_means = np.nanmean(X, axis=0)
    inds = np.where(np.isnan(X))
    X[inds] = np.take(col_means, inds[1])

    return X

def create_heamap(matrix):
    df = pd.DataFrame(matrix)
    df = df.reset_index().melt(id_vars='index', var_name='column', value_name='value')
    df.rename(columns={'index': 'row'}, inplace=True)
    df = df.sort_values(by=['column', "value"])


    # Create heatmap
    heatmap = alt.Chart(df).mark_rect().encode(
        x=alt.X('column:O', title='Columns'),
        y=alt.Y('row:O', title='Rows'),
        color=alt.Color('value:Q', scale=alt.Scale(scheme='greys'), title='Value'),
        tooltip=['row:O', 'column:O', 'value:Q']
    ).properties(
        title='Heatmap',
        width=200,
        height=500
    )

    return heatmap

def run_standard_nmf(X):
    model = NMF(n_components=4, init='random', random_state=0, max_iter=10000)
    W = model.fit_transform(X)
    H = model.components_

    return W, H

def nimfa_standard_nmf(X, rank=4):
    nmf = nimfa.Nmf(X, max_iter=100000, rank=rank, update='euclidean', objective='fro')
    estimates = nmf.estimate_rank(rank_range=range(2,20))
    print(estimates)
    nmf_fit = nmf()
    W = nmf_fit.basis()
    H = nmf_fit.coef()

    return W, H

def calculate_rmse(X, X_hat):
    return np.sqrt(np.mean(np.square(X - X_hat)))

for value in [1, 0.2]:

    X = get_gcb_matrix()
    # X = get_error_matrix()
    valid_value_quanitiy = int(X.shape[1] * value)
    null_mask = generate_random_mask(*X.shape, K=valid_value_quanitiy)

    fill_value = np.nan
    mean_imputed_X = np.where(null_mask == 0, fill_value, X)
    mean_imputed_X = fill_nan_values_average(mean_imputed_X)
    # mean_imputed_X = fill_nan_values_average(mean_imputed_X)

    # mean_imputed_X = np.where(mean_imputed_X >= 0.5, 1, mean_imputed_X)
    # mean_imputed_X = np.where(mean_imputed_X < 0, 0, mean_imputed_X)

    # W, H = run_standard_nmf(mean_imputed_X)   

    mse_values = []
    # ranks = [3,4,5,6]
    # for rank in ranks:
    W, H = nimfa_standard_nmf(mean_imputed_X, rank=5)
    rmse = calculate_rmse(X, np.matmul(W, H))
    mse_values.append(rmse)
    print(rmse)

    # mse_line = alt.Chart(pd.DataFrame({ 'mse': mse_values, 'rank': ranks })).mark_line().encode(
    #     x=alt.X('rank:N'),
    #     y=alt.Y('mse')
    # )

    # mse_line.save(f"./mse_line.pdf")

    # values_kept = str(int(value*100))
    # heatmap = create_heamap(np.flip(H.T, axis=1)).properties(title=f"Heatmap ({values_kept}% of original matrix in study)")
    # heatmap.save(f"./nmf{values_kept}.pdf")