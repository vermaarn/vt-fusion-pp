import numpy as np
from sklearn.decomposition import NMF
import pandas as pd
import altair as alt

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
    print(df.columns)
    df = df.sort_values(by="value")

    # Create heatmap
    heatmap = alt.Chart(df).mark_rect().encode(
        x=alt.X('column:O', title='Columns'),
        y=alt.Y('row:O', title='Rows'),
        color=alt.Color('value:Q', scale=alt.Scale(scheme='greys'), title='Value'),
        tooltip=['row:O', 'column:O', 'value:Q']
    ).properties(
        title='Heatmap',
        width=200,
        height=400
    )

    return heatmap

for value in [1]:
    # X = get_gcb_matrix()
    X = get_error_matrix()
    valid_value_quanitiy = int(X.shape[1] * value)
    null_mask = generate_random_mask(*X.shape, K=valid_value_quanitiy)
    mean_imputed_X = np.where(null_mask == 0, np.nan, X)
    mean_imputed_X = fill_nan_values_average(mean_imputed_X)

    model = NMF(n_components=5, init='random', random_state=0, max_iter=10000)

    W = model.fit_transform(mean_imputed_X)
    H = model.components_

    values_kept = str(int(value*100))
    heatmap = create_heamap(np.flip(H.T, axis=1)).properties(title=f"Heatmap ({values_kept}% of original matrix in GCB)")
    heatmap.save(f"./nmf{values_kept}.pdf")