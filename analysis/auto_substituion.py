import pandas as pd
import numpy as np
import altair as alt
from factor_analyzer.factor_analyzer import FactorAnalyzer
import random
alt.data_transformers.disable_max_rows()
import torch

rng = np.random.default_rng()

def replace_response_at_question_level(df_original, n=1135, n_questions=66, num_questions_changed=11, k=4):
    assert df_original.shape == (n, n_questions)
    
    df = df_original.copy()
    response_replacement = np.mean(df, axis=0)
    assert response_replacement.shape == (n_questions,)

    for p in range(n):
        random_q_array = rng.choice(np.arange(n_questions), size=num_questions_changed, replace=False)
        for random_q_idx in random_q_array:
            mean_answer = response_replacement[random_q_idx]
            df[p][random_q_idx] = mean_answer

    return df

def replace_response_at_question_level_nan(df_original, n=1135, n_questions=66, num_questions_changed=11, k=4):
    assert df_original.shape == (n, n_questions)
    
    nan_sub_df = df_original.copy()
    mean_sub_df = df_original.copy()
    response_replacement = np.mean(df_original, axis=0)
    assert response_replacement.shape == (n_questions,)

    for p in range(n):
        random_q_array = rng.choice(np.arange(n_questions), size=num_questions_changed, replace=False)
        for random_q_idx in random_q_array:
            mean_answer = response_replacement[random_q_idx]
            nan_sub_df[p][random_q_idx] = np.nan
            mean_sub_df[p][random_q_idx] = mean_answer

    return mean_sub_df, nan_sub_df

def replace_response_randomly(df_original, n=1135, n_questions=66, num_questions_changed=11):
    assert df_original.shape == (n, n_questions)
    df = df_original.copy()
    
    
    for p in range(n):
        random_q_array = rng.choice(np.arange(n_questions), size=num_questions_changed, replace=False)
        
        for random_q_idx in random_q_array:
            random_answer = rng.choice([0, 1])
            df[p][random_q_idx] = random_answer

    return df


def replace_response_nans(df_original, n=1135, n_questions=66, num_questions_changed=11):
    assert df_original.shape == (n, n_questions)
    df = df_original.copy()
    
    
    for p in range(n):
        random_q_array = rng.choice(np.arange(n_questions), size=num_questions_changed, replace=False)
        
        for random_q_idx in random_q_array:
            random_answer = rng.choice([0, 1])
            df[p][random_q_idx] = random_answer

    return df