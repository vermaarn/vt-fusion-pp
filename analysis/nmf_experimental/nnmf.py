import numpy as np
from sklearn.decomposition import NMF
import pandas as pd
import altair as alt
from auto_substituion import replace_response_at_question_level

gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                 "origStudy", "origStudy_taskCategorization",
                                 "graphType", "math_sum", "recruitmentPlatform"]
                                ].dropna()
gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
df = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()

def nnmf_laodings(df, k=4, verbose=False):
    # Sample non-negative data matrix (for example, user-item ratings)
    data = df.copy()

    # Define the number of components (latent features)
    n_components = 4

    # Initialize the NMF model
    nmf_model = NMF(n_components=n_components, init='random', random_state=42, max_iter=10000)

    # Fit the model to the data
    W = nmf_model.fit_transform(data)  # Matrix W (weights)
    H = nmf_model.components_          # Matrix H (features)

    # Approximate the original data by multiplying W and H
    reconstructed_data = np.dot(W, H)

    if verbose == True:
        # Display results
        print("Matrix W (User-Latent Matrix):")
        print(W)
        print("\nMatrix H (Latent-Item Matrix):")
        print(H)
        print("\nReconstructed Data Matrix:")
        print(reconstructed_data)

    return H, W, reconstructed_data

def make_heatmap(df, dict=None, order=None, columns=['Factor 1', 'Factor 2', 'Factor 3', 'Factor 4']):
    loadings, W, reconstructed_data = nnmf_laodings(df, 4)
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

# make_heatmap(df.copy()).properties(title=f"{0}").save("./nmf_matrix/no_sub.pdf")
alt.hconcat(
    *[
        make_heatmap(pd.DataFrame(replace_response_at_question_level(df, num_questions_changed=i))).properties(title=f"{i}") 
        for i in [0, 10, 20, 30, 40, 50, 60]
    ]
).resolve_scale(
    y='shared'
).properties(title="Mean Substitution Factor Loadings Across Varying Numbers of Item Imputations").save("./nmf_matrix/mean_sub.pdf")