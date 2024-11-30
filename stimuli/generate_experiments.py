import pandas as pd 
import numpy as np

rng = np.random.default_rng()
tests = [
    "ggr-mc", # 13 items
    "vlat", # 53 items
    "calvi", # 4515=60 items
    "brbf", # 48+18=66 items
    "wainer" # 32 items
]

SPLITS = 6

def assign_balanced_partitions(df, group_columns):
    """
    Assign balanced partitions to a DataFrame while ensuring:
    - Each partition has at least `min_items`.
    - No partition has more than `min_items + 1`.
    """
    # Shuffle the DataFrame for randomness
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Initialize partition counts
    partition_counts = {i: 0 for i in range(0, SPLITS)}
    partitions = []

    # Group by specified columns
    grouped = df.groupby(group_columns)
    min_items = len(df) // SPLITS
    
    for _, group in grouped:
        for _, row in group.iterrows():
            # Find partitions that are eligible
            eligible_partitions = [
                p for p, count in partition_counts.items()
                if count < min_items or count < min_items + 1
            ]
            
            # Prioritize partitions with fewer than min_items
            if any(partition_counts[p] < min_items for p in eligible_partitions):
                eligible_partitions = [
                    p for p in eligible_partitions if partition_counts[p] < min_items
                ]
            
            # Assign to the first eligible partition
            partition = eligible_partitions[0]
            partitions.append((row.name, partition))
            partition_counts[partition] += 1
    
    # Assign partition labels back to the DataFrame
    partition_map = dict(partitions)
    df['partition_group'] = df.index.map(partition_map)
    
    return df

def add_split_idx_df(orig_df, test_type):
    df = orig_df.copy().sample(frac=1, random_state=42).reset_index(drop=True)

    if test_type == 'brbf':
        df['chart_type'] = df['chart_type'].apply(lambda r : "-".join(r.split("-")[0:-1]))
        df = assign_balanced_partitions(df, "chart_type")
        
    elif test_type == 'wainer':
        df = assign_balanced_partitions(df, "chart_type")

    elif test_type == 'vlat':
        df = assign_balanced_partitions(df, "chart_type")
       
    elif test_type == 'calvi':
        df['trick'] = df.apply(lambda r : r['image_file'].startswith("T"), axis=1)
        df = assign_balanced_partitions(df, ["chart_type", "trick"])
        # df_trick = df[df['trick'] == 1].sample(frac=1, random_state=42).reset_index(drop=True)
        # df_reg = df[df['trick'] == 0].sample(frac=1, random_state=42).reset_index(drop=True)

        # df_reg['partition_group'] = (
        #     df_reg.groupby("chart_type")
        #     .cumcount()
        #     .apply(lambda r: (r % SPLITS) + 1)
        # )

        # df_trick['partition_group'] = (
        #     df_trick.groupby("chart_type")
        #     .cumcount()
        #     .apply(lambda r: (r % SPLITS) + 1)
        # )

        # df = pd.concat([df_reg, df_trick]).reset_index(drop=True)

    elif test_type == 'ggr-mc':

        df = assign_balanced_partitions(df, "chart_type")
        swap_arr = df['partition_group'].tolist()
        if SPLITS == 3:
            swap_arr[0] = 2 # group 2 needs 1 more item
        # elif SPLITS == 6:
        #     swap_arr[0] = 5
        df['partition_group'] = swap_arr



    print(test_type, df[['partition_group']].value_counts().reset_index())
    return df


def save_all_tests():
    test_dfs = []
    for test in tests:
        test_df = pd.read_csv(f"https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/{test}/questions.csv")
        test_df = test_df.rename(columns={'graph_type': 'chart_type'})
        test_df['text_input_type'] = 'multiple_choice_question'
        test_df['test_type'] = test
        test_df = add_split_idx_df(test_df, test_type=test)
        test_df = test_df.sample(frac=1, random_state=42).reset_index(drop=True)
        test_dfs.append(test_df)
        
    test_dfs = pd.concat(test_dfs)
    test_dfs = test_dfs.replace({
        "TRUE": "True",
        "FALSE": "False"
    })
    
    test_dfs.sort_values(by="partition_group").to_csv("./experiments.csv")
    

save_all_tests()