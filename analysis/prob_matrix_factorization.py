import numpy as np
import altair as alt
import pandas as pd
from auto_substituion import replace_response_at_question_level, replace_response_at_question_level_nan

class PMF:
    def __init__(self, num_users, num_items, num_factors=10, learning_rate=0.01, lambda_u=0.1, lambda_v=0.1, num_epochs=50):
        self.num_users = num_users          # Number of users (rows)
        self.num_items = num_items          # Number of items (columns)
        self.num_factors = num_factors      # Number of latent factors (dimensions)
        self.learning_rate = learning_rate  # Learning rate for gradient descent
        self.lambda_u = lambda_u            # Regularization for user matrix
        self.lambda_v = lambda_v            # Regularization for item matrix
        self.num_epochs = num_epochs        # Number of iterations for optimization

    def fit(self, ratings):
        # Initialize user (U) and item (V) latent matrices
        self.U = np.random.normal(0, 0.1, (self.num_users, self.num_factors))
        self.V = np.random.normal(0, 0.1, (self.num_items, self.num_factors))

        # Indices of observed entries
        observed = ~np.isnan(ratings)
        
        # Train with gradient descent
        for epoch in range(self.num_epochs):
            for i, j in zip(*np.where(observed)):
                # Compute the error for observed entries
                prediction = self.U[i, :].dot(self.V[j, :].T)
                error = ratings[i, j] - prediction

                # Update latent factors with gradient descent
                self.U[i, :] += self.learning_rate * (error * self.V[j, :] - self.lambda_u * self.U[i, :])
                self.V[j, :] += self.learning_rate * (error * self.U[i, :] - self.lambda_v * self.V[j, :])

    def compute_bic(self, ratings, observed):
        # Calculate the sum of squared errors for observed entries
        squared_error = 0
        for i, j in zip(*np.where(observed)):
            prediction = self.U[i, :].dot(self.V[j, :].T)
            squared_error += (ratings[i, j] - prediction) ** 2

        # Approximate log-likelihood as negative half of squared error
        log_likelihood = -0.5 * squared_error
        
        # Number of parameters in the model (for BIC, counts total entries in U and V)
        num_parameters = self.num_users * self.num_factors + self.num_items * self.num_factors
        num_observed_entries = np.sum(observed)

        # Compute BIC
        bic = -2 * log_likelihood + num_parameters * np.log(num_observed_entries)
        return bic

    def predict(self):
        # Return the full matrix of predictions
        return self.U.dot(self.V.T)

# Function to use the elbow method with BIC
def elbow_method_bic(ratings, num_factors_list, learning_rate=0.01, lambda_u=0.1, lambda_v=0.1, num_epochs=50):
    observed = ~np.isnan(ratings)
    bics = []

    # Loop over different numbers of factors
    for k in num_factors_list:
        print(f"Training PMF with {k} factors...")

        # Initialize and fit the PMF model
        num_users, num_items = ratings.shape
        pmf = PMF(num_users=num_users, num_items=num_items, num_factors=k, learning_rate=learning_rate, lambda_u=lambda_u, lambda_v=lambda_v, num_epochs=num_epochs)
        pmf.fit(ratings)

        # Calculate BIC for the current number of factors
        bic = pmf.compute_bic(ratings, observed)
        bics.append(bic)
        print(f"Factors: {k}, BIC: {bic}")

    # Prepare data for Altair
    bic_data = pd.DataFrame({
        'Number of Factors': num_factors_list,
        'BIC Score': bics
    })

    # Plot the BIC scores with Altair
    chart = alt.Chart(bic_data).mark_line(point=True).encode(
        x=alt.X('Number of Factors', title='Number of Factors (k)'),
        y=alt.Y('BIC Score', title='BIC Score')
    ).properties(
        title="Elbow Method for Optimal Number of Factors Using BIC"
    )
    chart.save("./pmf.pdf")

    return num_factors_list[np.argmin(bics)], bics

# Sample data
# ratings = np.array([
#     [5, 3, np.nan, 1],
#     [4, np.nan, np.nan, 1],
#     [1, 1, np.nan, 5],
#     [1, np.nan, np.nan, 4],
#     [np.nan, 1, 5, 4]
# ])

gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                    "origStudy", "origStudy_taskCategorization",
                                    "graphType", "math_sum", "recruitmentPlatform"]
                                ].dropna()
gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
df = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()
transformed_df, nan_sub_df = replace_response_at_question_level_nan(df, num_questions_changed=10)
mask_transformed = ~np.isnan(nan_sub_df)

# Define number of factors to test
num_factors_list = [2, 3, 4, 5]

# Run elbow method with BIC
best_k, bic_scores = elbow_method_bic(nan_sub_df, num_factors_list)
print(f"Optimal number of factors according to BIC: {best_k}")
