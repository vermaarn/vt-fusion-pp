"""
Tests for the example module.
"""

import pandas as pd
import pytest

from feature_discovery import example


def test_hello_world():
    """Test the hello_world function."""
    assert example.hello_world() == "Hello from feature_discovery!"


def test_example_function():
    """Test the example_function with a simple DataFrame."""
    # Create test data
    data = pd.DataFrame({
        'A': [1, 2, 3],
        'B': [4, 5, 6]
    })
    
    # Test the function
    result = example.example_function(data)
    
    # Verify the result
    assert isinstance(result, pd.DataFrame)
    assert result.equals(data)  # Since we're just copying the data
    assert result is not data  # Verify it's a copy 