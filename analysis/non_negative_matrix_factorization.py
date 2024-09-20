import numpy as np

def nmf_with_missing(V, mask, rank=2, max_iter=100, tol=1e-4):
    """
    Perform Non-negative Matrix Factorization on data with missing values.

    Parameters:
    - V: (n x m) data matrix with missing entries set to zero.
    - mask: (n x m) binary mask matrix where 1 indicates observed data and 0 indicates missing data.
    - rank: The number of latent features.
    - max_iter: Maximum number of iterations.
    - tol: Tolerance for convergence.

    Returns:
    - W: (n x rank) matrix.
    - H: (rank x m) matrix.
    """
    np.random.seed(0)  # For reproducibility
    n, m = V.shape
    W = np.random.rand(n, rank)
    H = np.random.rand(rank, m)

    # To prevent division by zero
    epsilon = 1e-10

    for iteration in range(max_iter):
        V_hat = np.dot(W, H)
        V_hat = np.clip(V_hat, epsilon, None)  # Ensure no zeros

        # Update H
        numerator = np.dot(W.T, mask * V)
        denominator = np.dot(W.T, mask * V_hat) + epsilon
        H *= numerator / denominator

        V_hat = np.dot(W, H)
        V_hat = np.clip(V_hat, epsilon, None)

        # Update W
        numerator = np.dot(mask * V, H.T)
        denominator = np.dot(mask * V_hat, H.T) + epsilon
        W *= numerator / denominator

        # Compute the approximation error on observed data
        error = np.sum(mask * (V - np.dot(W, H)) ** 2)
        if error < tol:
            print(f"Converged at iteration {iteration}")
            break

    return W, H

# Example usage
if __name__ == "__main__":
    # Sample data matrix V with missing entries as zeros
    V = np.array([
        [1, 0, 1, np.nan],
        [1, 1, np.nan, 0],
        [0, np.nan, 0, 1],
        [np.nan, 1, 0, 0]
    ])

    # Create a mask matrix where observed data is 1 and missing data is 0
    mask = ~np.isnan(V)
    V_filled = np.nan_to_num(V, nan=0.0)  # Replace NaNs with zeros for initial computation

    # Perform NMF
    W, H = nmf_with_missing(V_filled, mask.astype(float), rank=2, max_iter=500)

    # Impute missing values
    V_imputed = np.dot(W, H)
    V_imputed = np.where(mask, V, V_imputed)  # Keep original values where data was observed

    print("Original Data with Missing Entries:")
    print(V)
    print("\nImputed Data:")
    print(V_imputed)
