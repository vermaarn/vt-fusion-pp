import pandas as pd
import numpy as np

rng = np.random.default_rng()


# Example data creation (replace these with your actual dataframes)
# A = pd.DataFrame({'data': range(13), 'dataset': 'A'})
# B = pd.DataFrame({'data': range(53), 'dataset': 'B'})
# C = pd.DataFrame({'data': range(60), 'dataset': 'C'})
# D = pd.DataFrame({'data': range(72), 'dataset': 'D'})
# E = pd.DataFrame({'data': range(32), 'dataset': 'E'})

# # Add a dataset label
# A['source'] = 'A'
# B['source'] = 'B'
# C['source'] = 'C'
# D['source'] = 'D'
# E['source'] = 'E'

# # Combine all dataframes into one
# combined_df = pd.concat([A, B, C, D, E], ignore_index=True)

def assign_balanced_partitions(df, group_columns):
    """
    Assign balanced partitions to a DataFrame (in 'partition_group' column) while ensuring:
    - Each partition has at least `min_items`.
    - No partition has more than `min_items + 1`.
    """
    # Shuffle the DataFrame for randomness
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df["partition_group"] = -1 # for debugging reasons
    min_items = len(df)

    groups = df.groupby(group_columns)

    i = 0
    curr_i = 0 
    for _, group in groups:
        group_indices = group.index
        group_partition = [] 
        while i < len(group_indices):
            group_partition.append(curr_i % SPLITS)
            i += 1
            curr_i += 1

        i = 0
        df.loc[group_indices, "partition_group"] = group_partition

    
    return df


tests = [
    "ggr-mc", # 13 items
    "vlat", # 53 items
    "calvi", # 4515=60 items
    "brbf", # 36+36=72 items
    "wainer" # 32 items
]
SPLITS = 5

def fetch_all_tests(tests):
    test_dfs = []
    test_order = list(range(len(tests)))
    rng.shuffle(test_order)

    for i, test in enumerate(tests):
        test_df = pd.read_csv(f"https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/{test}/questions.csv")
        test_df = test_df.rename(columns={'graph_type': 'chart_type'})
        test_df['text_input_type'] = 'multiple_choice_question'
        test_df['test_type'] = str(i) + "_" + test

        if test == "calvi":
            test_df['test_type'] = test_df.apply(lambda r : r['test_type'] + "*" + r['image_file'][0], axis=1)
            test_df['chart_type'] = test_df.apply(lambda r : r['image_file'][0] + "-" + r['chart_type'], axis=1)
        if test == 'brbf':
            test_df['test_type'] = test_df['test_type'] + '*' + test_df['chart_type'].apply(lambda c : ''.join(c.split(".")[0].split('-')[:-1]))
        if test == 'wainer':
            test_df['test_type'] = test_df['test_type'] + '*' + test_df['chart_type']
        
        test_dfs.append(test_df)
        
    test_dfs = pd.concat(test_dfs).reset_index(drop=True)

    test_dfs['random_tie_breaker'] = np.random.rand(len(test_dfs))
    test_dfs = test_dfs.sort_values(by=["test_type", "random_tie_breaker"])
    test_dfs = test_dfs.drop(columns=['random_tie_breaker'])
    return test_dfs




combined_df = fetch_all_tests(tests = [
    "ggr-mc",
    "vlat", 
    "calvi",
    "brbf",
    'wainer'
])

new_rows = []
for i, row in combined_df.iterrows():
    row['partition_group'] = i % SPLITS
    new_rows.append(row.to_dict())

partitioned_df = pd.DataFrame(new_rows)
partitioned_df = partitioned_df.sort_values(by='partition_group')
partitioned_df['test_type'] = partitioned_df['test_type'].apply(lambda t : t.split("*")[0])

partitioned_df.to_csv("./experiments.csv")

# new_rows.groupby("partition").apply(lambda g : print(g.iloc[0]['partition_group'], g[['test_type']].value_counts(), "\n"))
partitioned_df.groupby("partition_group").apply(lambda g : print(g[g['test_type'] == 'wainer'][['question']].nunique(), "\n"))

