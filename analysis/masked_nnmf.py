import numpy as np

# https://amirhkhalilian.github.io/blog/MaskedNMF/
import numpy as np

def masked_nmf(D, mask, rank, max_iter=500, tol=1e-4):
    """
    Masked Non-negative Matrix Factorization
    
    Parameters:
    - D: Data matrix (m x n)
    - mask: Mask matrix (m x n), 1 for observed, 0 for missing data
    - rank: Number of latent factors
    - max_iter: Maximum number of iterations
    - tol: Tolerance for convergence
    
    Returns:
    - W: Left factor matrix (m x rank)
    - H: Right factor matrix (rank x n)
    """
    
    # Initialize W and H with random non-negative values
    m, n = D.shape
    W = np.random.rand(m, rank)
    H = np.random.rand(rank, n)

    masked_D = mask * D  # Element-wise masking of D
    
    for iteration in range(max_iter):
        # Update H
        WH = np.dot(W, H)
        H_update_numerator = np.dot(W.T, mask * D)
        H_update_denominator = np.dot(W.T, mask * WH) + 1e-10
        H *= H_update_numerator / H_update_denominator
        
        # Update W
        WH = np.dot(W, H)
        W_update_numerator = np.dot(mask * D, H.T)
        W_update_denominator = np.dot(mask * WH, H.T) + 1e-10
        W *= W_update_numerator / W_update_denominator
        
        # Calculate the masked reconstruction error
        WH = np.dot(W, H)
        reconstruction_error = np.linalg.norm(mask * (D - WH)) # ord='fro'
        
        if reconstruction_error < tol:
            print(f'Converged at iteration {iteration} with error {reconstruction_error}')
            break

    return W, H

D = np.array([[1, 2, np.nan], [4, np.nan, 6], [7, 8, 9]])
mask = ~np.isnan(D)  # Mask with 1 for observed, 0 for missing
D[np.isnan(D)] = 0  # Replace NaNs with zeros for the computation
rank = 2

W, H = masked_nmf(D, mask, rank)
print("W:", W)
print("H:", H)