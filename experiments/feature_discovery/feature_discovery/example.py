"""
Example module demonstrating basic package functionality.
"""

import numpy as np
import pandas as pd


def hello_world():
    """Return a greeting message."""
    return "Hello from feature_discovery!"


def example_function(data: pd.DataFrame) -> pd.DataFrame:
    """
    Example function that processes a DataFrame.
    
    Args:
        data (pd.DataFrame): Input DataFrame
        
    Returns:
        pd.DataFrame: Processed DataFrame
    """
    # Add your implementation here
    return data.copy() 