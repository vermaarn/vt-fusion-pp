import numpy as np
import torch
import torch.nn.functional as F
import torch.optim as optim
import matplotlib.pyplot as plt

def fit_masked_pmf_with_custom_bic(
    M, mask, k,
    max_steps=10000, lr=1e-2, weight_decay=1e-3, verbose=False
):
    """
    Fit a Bernoulli PMF (Probabilistic Matrix Factorization) model
    to the partially observed binary matrix M using a masked BCE loss,
    then compute BIC using the custom definition:

        chi_square_statistic = log_likelihood_fitted * (
            (n_obs - 1) - (2*n_features + 5)/6 - (2*n_factors)/3
        )
        
        dof = n_features*(n_features-1)/2 - n_features*n_factors
              + n_factors*(n_factors-1)/2
        
        bic = chi_square_statistic - (dof * ln(n_obs))
    
    Args:
        M (torch.Tensor): 
            (n x i) float32 binary matrix (0/1). Unobserved entries are 0
            (or any placeholder), but used only if mask=1 there.
        mask (torch.Tensor): 
            (n x i) float32 {0,1}, where 1 = observed, 0 = missing.
        k (int): Number of latent factors.
        max_steps (int): Number of gradient steps.
        lr (float): Learning rate for Adam.
        weight_decay (float): L2 regularization (MAP).
        verbose (bool): If True, print training loss periodically.
        
    Returns:
        (L, F_, final_loss, bic):
            L, F_: the learned user/item factors as (n x k) and (i x k) Tensors.
            final_loss: the final masked BCE (average over observed entries).
            bic: the BIC computed with the custom formula.
    """
    # Dimensions
    n, i = M.shape  # n users (obs), i items (features)
    # number of observed (non-missing) entries in the data matrix:
    # n_observed = int(mask.sum().item())
    n_observed = n * i
    
    # Initialize latent factors
    L = torch.randn((n, k), requires_grad=True)
    F_ = torch.randn((i, k), requires_grad=True)
    
    optimizer = optim.Adam([L, F_], lr=lr, weight_decay=weight_decay)
    
    # Masked BCE loss function
    def masked_bce_loss(logits, targets, mask_):
        """
        logits: (n, i) raw scores from L@F_.T
        targets: (n, i) in {0,1}
        mask_: (n, i) in {0,1}, 1 means 'observed'
        """
        bce_per_entry = F.binary_cross_entropy_with_logits(
            logits, targets, reduction='none'
        )
        masked_bce = bce_per_entry * mask_
        return masked_bce.sum() / (mask_.sum() + 1e-8)
    
    # Training loop
    for step in range(max_steps):
        optimizer.zero_grad()
        logits = L @ F_.T  # shape (n, i)
        loss = masked_bce_loss(logits, M, mask)
        loss.backward()
        optimizer.step()
        
        if verbose and (step % 200 == 0 or step == max_steps - 1):
            print(f"[Step={step}] Loss={loss.item():.4f}")
    
    final_loss = loss.item()
    
    # ---- Compute the custom BIC ----
    # log_likelihood_fitted = model log-likelihood at optimum
    # For Bernoulli: negative log-likelihood = final_loss * n_observed
    # => log_likelihood_fitted = - (final_loss * n_observed)
    log_likelihood_fitted = -final_loss * n_observed
    
    # We'll interpret:
    # n_obs = n (the # of participants/rows)
    # n_features = i (the # of items/columns)
    # n_factors = k
    n_obs = n
    n_features = i
    n_factors = k
    
    # 1) chi_square_statistic
    chi_square_statistic = log_likelihood_fitted * (
        (n_obs - 1)
        - ((2 * n_features) + 5) / 6
        - (2 * n_factors) / 3
    )
    
    # 2) degrees of freedom
    dof = (
        (n_features * (n_features - 1)) / 2
        - (n_features * n_factors)
        + (n_factors * (n_factors - 1) / 2)
    )
    
    # 3) final BIC
    bic = chi_square_statistic - (dof * np.log(n_obs))
    
    return L.detach(), F_.detach(), final_loss, bic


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

def get_random_matricies():
    rng = np.random.default_rng(42)
    
    # Suppose we have 50 participants, 20 items
    n_users = 5000
    n_items = 20
    true_k = 5
    
    # Generate "true" latent factors for simulation
    L_true = rng.normal(0, 1, (n_users, true_k))
    F_true = rng.normal(0, 1, (n_items, true_k))
    
    # True logits => shape (50, 20)
    logits_true = L_true @ F_true.T
    # Convert to probabilities
    probs_true = 1 / (1 + np.exp(-logits_true))
    # Sample binary outcomes
    M_full = (rng.random(logits_true.shape) < probs_true).astype(float)
    
    # Create partial observations: only 40% are "observed"
    mask_full = (rng.random(M_full.shape) < 0.4).astype(float)
    # We'll store unobserved as 0 but rely on the mask to ignore them
    M_obs = M_full * mask_full
    
    # Convert to torch
    M_torch = torch.tensor(M_obs, dtype=torch.float32)
    mask_torch = torch.tensor(mask_full, dtype=torch.float32)

    return M_torch, mask_torch


def demo_custom_bic():
    """
    Demonstration of fitting a Bernoulli PMF with partial data
    and computing BIC via the user-supplied formula.
    """

    M_torch = get_gcb_matrix()
    n, m = M_torch.shape
    # mask_torch = generate_random_mask(n, m, 66)
    mask_torch = torch.zeros((n, m), dtype=int)
    # M_torch, mask_torch = get_random_matricies()
    
    
    # Fit with different k values, compute BIC
    candidate_ks = [2, 3, 4, 5, 6, 7, 8]
    results = {}
    
    for k in candidate_ks:
        L_est, F_est, final_loss, bic = fit_masked_pmf_with_custom_bic(
            M_torch, mask_torch, k,
            max_steps=10000, lr=1e-2, weight_decay=1e-3,
            verbose=False
        )
        results[k] = (final_loss, bic)
        print(f"k={k}, final_loss={final_loss:.4f}, BIC={bic:.3f}")
    
    # Plot BIC vs k
    ks = list(results.keys())
    bics = [results[k][1] for k in ks]
    plt.figure(figsize=(7,5))
    plt.plot(ks, bics, marker='o')
    plt.title("Custom BIC vs Number of Factors (k)")
    plt.xlabel("k (latent dimension)")
    plt.ylabel("BIC (according to user formula)")
    plt.grid(True)
    plt.show()


if __name__ == "__main__":
    demo_custom_bic()
