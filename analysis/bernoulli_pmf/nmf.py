import numpy as np

def binary_nmf_with_missing_values(V, mask, rank, max_iter=100, tol=1e-4):
    """
    Perform Binary Non-Negative Matrix Factorization (BNMF) with missing values.

    Parameters:
    - V: binary matrix (2D numpy array) with missing values indicated by NaN.
    - mask: binary mask matrix (1 for observed, 0 for missing).
    - rank: rank of factorization (number of latent features).
    - max_iter: maximum number of iterations.
    - tol: convergence tolerance for stopping criterion.

    Returns:
    - W: factor matrix 1 (non-negative).
    - H: factor matrix 2 (non-negative).
    - loss_history: list of reconstruction losses.
    """
    # Initialize W and H with random non-negative values
    np.random.seed(42)
    m, n = V.shape
    W = np.abs(np.random.rand(m, rank))
    H = np.abs(np.random.rand(rank, n))

    # Replace NaNs in V with zeros for computation
    V_filled = np.nan_to_num(V, nan=0)

    # Track loss history
    loss_history = []

    for iteration in range(max_iter):
        # Reconstruct V
        V_hat = np.dot(W, H)

        # Compute the masked loss (ignoring missing values)
        loss = np.sum(mask * (V - V_hat) ** 2)
        loss_history.append(loss)

        # Check convergence
        if iteration > 0 and abs(loss_history[-2] - loss) < tol:
            break

        # Update rules for W and H (multiplicative update rules)
        W_update_numer = np.dot(mask * V_filled, H.T)
        W_update_denom = np.dot(mask * V_hat, H.T) + 1e-9  # Avoid division by zero
        W *= W_update_numer / W_update_denom

        H_update_numer = np.dot(W.T, mask * V_filled)
        H_update_denom = np.dot(W.T, mask * V_hat) + 1e-9
        H *= H_update_numer / H_update_denom

    return W, H, loss_history

# Example usage
V = np.array([[1, 0, np.nan], [np.nan, 1, 1], [0, 1, np.nan]])
mask = ~np.isnan(V).astype(float)  # Create a binary mask (1 for observed, 0 for missing)
rank = 2

W, H, loss_history = binary_nmf_with_missing_values(V, mask, rank)

# Reconstruct the matrix
V_reconstructed = np.dot(W, H)

print("Original Matrix (with NaNs):\n", V)
print("Mask Matrix:\n", mask)
print("Reconstructed Matrix:\n", V_reconstructed)
print("Loss History:\n", loss_history)