import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from sklearn.model_selection import train_test_split
import pandas as pd
# from auto_substituion import replace_response_at_question_level_nan

rng = np.random.default_rng()

def get_df():
    gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
    analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                    "origStudy", "origStudy_taskCategorization",
                                    "graphType", "math_sum", "recruitmentPlatform"]
                                    ].dropna()
    gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
    df = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()
    return df


data = get_df()
n_users = data.shape[0]  # Number of users
n_items = data.shape[1]   # Number of items
# data = np.random.binomial(1, 0.1, size=(n_users, n_items))  # Sparse binary interactions

train_data, test_data = train_test_split(data, test_size=0.2, random_state=42)

class BernoulliPMF(nn.Module):
    def __init__(self, n_users, n_items, n_factors):
        super(BernoulliPMF, self).__init__()
        self.user_factors = nn.Embedding(n_users, n_factors)
        self.item_factors = nn.Embedding(n_items, n_factors)

        nn.init.normal_(self.user_factors.weight, std=0.01)
        nn.init.normal_(self.item_factors.weight, std=0.01)

    def forward(self, user, item):
        user_embedding = self.user_factors(user)
        item_embedding = self.item_factors(item)
        # Apply sigmoid to interpret as probability
        return torch.sigmoid((user_embedding * item_embedding).sum(1))

def prepare_data(matrix):
    users, items, ratings = [], [], []
    for u in range(matrix.shape[0]):
        for i in range(matrix.shape[1]):
            if matrix[u, i] >= 0:  # Include all interactions (binary)
                users.append(u)
                items.append(i)
                ratings.append(matrix[u, i])
    return users, items, ratings

def train_model(model, train_data, epochs=20, lr=0.01, lambda_reg=0.1):
    optimizer = optim.Adam(model.parameters(), lr=lr)
    criterion = nn.BCELoss()  # Binary cross-entropy for Bernoulli

    users, items, ratings = prepare_data(train_data)
    users = torch.LongTensor(users)
    items = torch.LongTensor(items)
    ratings = torch.FloatTensor(ratings)

    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()
        predictions = model(users, items)
        loss = criterion(predictions, ratings)
        reg_loss = lambda_reg * (model.user_factors.weight.norm(2) + model.item_factors.weight.norm(2))
        total_loss = loss + reg_loss
        total_loss.backward()
        optimizer.step()

    return model

def compute_bic_pmf(model, test_data, n_factors):
    """Compute the BIC based on the log-likelihood from binary cross-entropy loss."""
    model.eval()
    users, items, ratings = prepare_data(test_data)
    users = torch.LongTensor(users)
    items = torch.LongTensor(items)
    ratings = torch.FloatTensor(ratings)

    with torch.no_grad():
        predictions = model(users, items)
        # Binary cross-entropy loss (interpreted as negative log-likelihood)
        bce_loss = nn.BCELoss()(predictions, ratings).item()
        log_likelihood = -bce_loss * len(ratings)  # Total log-likelihood

    # Number of parameters in the model
    n_params = (n_users * n_factors) + (n_items * n_factors)

    # Calculate BIC
    n_ratings = len(ratings)
    bic = n_params * np.log(n_ratings) - 2 * log_likelihood

    return bic

# Main loop to find the optimal number of factors
n_factors_options = list(range(2,10))
best_bic = float('inf')
best_n_factors = None
bic_values = {}

for n_factors in n_factors_options:
    print(f"Training model with n_factors = {n_factors}")
    pmf_model = BernoulliPMF(n_users, n_items, n_factors)
    pmf_model = train_model(pmf_model, train_data, epochs=20, lr=0.01, lambda_reg=0.1)
    
    bic = compute_bic_pmf(pmf_model, test_data, n_factors)
    bic_values[n_factors] = bic
    
    print(f"BIC for n_factors = {n_factors}: {bic:.4f}")
    
    if bic < best_bic:
        best_bic = bic
        best_n_factors = n_factors

print(f"\nOptimal number of factors: {best_n_factors} with BIC: {best_bic:.4f}")
