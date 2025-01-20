import math
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import matplotlib.pyplot as plt
import pandas as pd


class BernoulliPMF(nn.Module):
    def __init__(self, num_users, num_items, k):
        super().__init__()
        self.user_factors = nn.Parameter(torch.randn(num_users, k) * 0.01)
        self.item_factors = nn.Parameter(torch.randn(k, num_items) * 0.01)
        
    def forward(self, user_idx, item_idx):
        u_vecs = self.user_factors[user_idx]
        i_vecs = self.item_factors[:, item_idx].T
        logits = torch.sum(u_vecs * i_vecs, dim=1)
        return torch.sigmoid(logits)

def train_pmf(data, mask, k, num_epochs=50, lr=1e-2):
    N, D = data.shape
    model = BernoulliPMF(N, D, k)
    optimizer = optim.Adam(model.parameters(), lr=lr)

    user_ids, item_ids = mask.nonzero(as_tuple=True)
    user_ids = user_ids.to(data.device)
    item_ids = item_ids.to(data.device)

    for epoch in range(num_epochs):
        model.train()
        optimizer.zero_grad()

        p = model(user_ids, item_ids)
        x_obs = data[user_ids, item_ids]
        eps = 1e-10
        neg_log_likelihood = -torch.sum(
            x_obs * torch.log(p + eps) + (1 - x_obs) * torch.log(1 - p + eps)
        )

        neg_log_likelihood.backward()
        optimizer.step()

    return model, neg_log_likelihood.item()

def compute_bic(neg_log_likelihood, N, D, K, mask):
    M = mask.sum().item()
    p = N*K + K*D
    bic = 2.0 * neg_log_likelihood + p * math.log(M)
    return bic


def get_error_matrix():
    data = pd.read_csv("/Users/arnav/Desktop/vt-fusion/analysis/data_processing/participant_responses.csv")
    data = data[['is_correct', 'question_image', 'participant_id']]

    # create matrix with N rows and I columns (# of items)
    data = data.pivot(index="participant_id", columns="question_image", values="is_correct").to_numpy()
    data = torch.tensor(data, dtype=torch.float32)
    mask = torch.tensor(np.isnan(data)) 

    return data, mask

import pandas as pd
def get_gcb_matrix():
    gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
    analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                     "origStudy", "origStudy_taskCategorization",
                                     "graphType", "math_sum", "recruitmentPlatform"]
                                    ].dropna()
    gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]
    df = analysis_df.pivot(index='gameID', columns='gcbID', values='accuracy').to_numpy()
    data = torch.tensor(df, dtype=torch.float32)

    return data

def generate_random_mask(n, m, K):
    if K > m:
        raise ValueError("K cannot be greater than the number of columns (m).")
    
    matrix = np.zeros((n, m), dtype=int)
    
    for i in range(n):
        ones_positions = np.random.choice(m, K, replace=False)  # Select K unique indices
        matrix[i, ones_positions] = 1  # Place 1s at these indices
    
    matrix = torch.tensor(matrix, dtype=torch.float32)

    return matrix

# data, mask = get_error_matrix()
data = get_gcb_matrix()
N, D = data.shape
mask = torch.ones((N, D), dtype=int)

K_candidates = [2, 3, 4, 5, 6, 7, 8, 9, 10]

results = []
for k in K_candidates:
    model_k, final_nll_k = train_pmf(data, mask, k, num_epochs=100, lr=1e-2)
    bic_k = compute_bic(final_nll_k, N, D, k, mask)
    results.append((k, final_nll_k, bic_k))
    print(f"K={k} | Negative log-likelihood={final_nll_k:.2f} | BIC={bic_k:.2f}")

best_k, _, best_bic = min(results, key=lambda x: x[2])
print("\nBest K by BIC:", best_k)

# (Optional) Elbow plot of BIC vs K
plt.figure(figsize=(8,5))
plt.plot([r[0] for r in results], [r[2] for r in results], marker='o')
plt.xlabel('Number of latent factors (K)')
plt.ylabel('BIC')
plt.title('Model Selection via BIC')
plt.show()