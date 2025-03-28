import pandas as pd
import numpy as np
from numpy.random import Generator, PCG64
from joblib import Parallel, delayed

rng = Generator(PCG64())

def bootstrap_ci(
        data: pd.DataFrame,
        measure: str,
        id_col: str,
        n_iterations=1000,
        statistic=np.mean
    ):
    """Create bootstrapped confidence interval by levels
    """
    
    items = list(data[id_col].unique())
    n_size = len(items)
    df = data.copy()

    def bootstrap_iteration(data, chosen_items):
        filter_df = pd.concat(
            [data[data[id_col].isin([item])] for item in chosen_items]
        )
        
        bs_mean = statistic(filter_df[measure]) 
        return (bs_mean, list(chosen_items))

    qset_means = Parallel(n_jobs=-1)(
        delayed(bootstrap_iteration)(
            df.copy(),
            rng.choice(items, n_size,  replace=True)
        ) for _ in range(n_iterations)
    )
    
    means = []
    qs_used = []
    means = [bs_mean for bs_mean, chosen_qs in qset_means]
 
    # 95% confidence interval
    lower = np.percentile(means, 2.5)
    upper = np.percentile(means, 97.5)
    
    return lower, upper

def create_confidence_interval_df(
    data: pd.DataFrame,
    measure, 
    id_col,
    condition_col,
    statistic=np.mean
):
    """ create the dataframe for 95% bootstrapped confidence interval
    data: dataset
    measure: dependent variable
    id_col: units to bootstrap along (e.g. participant_d or item_id)
    condition_col: the different conditions of the experiments
    """
    
    data_list = []

    for condition in data[condition_col].unique():
        condition_data = data[data[condition_col] == condition]

        lower, upper = bootstrap_ci(condition_data, measure=measure, statistic=statistic, id_col=id_col)
        mean = condition_data[measure].mean()
        
        data_list.append({
            "category": condition,
            "mean": mean,
            "ci_upper": upper, 
            "ci_lower": lower,
        })

    ci_df = pd.DataFrame(data_list)

    item_level_data = data.rename(columns={
        condition_col: 'category', 
    }).groupby([id_col, 'category'])[measure].mean().reset_index()

    return item_level_data, ci_df
