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

SPLITS = 4

def assign_wainer_balanced_partitions(df: pd.DataFrame):
    """
    Assign balanced partitions to a DataFrame (in 'partition_group' column) while ensuring:
    - Each partition has at least `min_items`.
    - No partition has more than `min_items + 1`.
    """
    
    # df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    question_list = rng.permutation(list(df['question'].unique()))
    chart_type_list = rng.permutation(list(df['chart_type'].unique()))
    chart_type_list = [chart for chart in chart_type_list for _ in range(2)]

    partitions = { 
        i: {
            'question': [], 
            'chart_type': []
        } for i in range(SPLITS)
    }

    for i in range(SPLITS):
        partitions[i] = {
            'question': question_list, 
            'chart_type': chart_type_list
        }
        chart_type_list = chart_type_list[2:] + chart_type_list[:2]


    df_arr = []
    for p in range(SPLITS):
        partition = partitions[p]
        for i in range(len(df['question'].unique())):
            row = df[
                (df['question'] == partition['question'][i]) &
                (df['chart_type'] == partition['chart_type'][i])
            ].iloc[0]
            row['partition_group'] = p
            df_arr.append(row.to_dict())

    df_arr = pd.DataFrame(df_arr).reset_index(drop=True)
    return df_arr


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

def add_split_idx_df(orig_df, test_type):
    df = orig_df.copy().sample(frac=1, random_state=42).reset_index(drop=True)

    if test_type == 'brbf':
        df['chart_type'] = df['chart_type'].apply(lambda r : "-".join(r.split("-")[0:-1]))
        df = assign_balanced_partitions(df, "chart_type")
        
    elif test_type == 'wainer':
        # make it so that there is an even distribution of graphs
        # i.e. 2 of each graph
        # df['question_chart'] = df['question'] + "_" + df['chart_type']
        df = assign_wainer_balanced_partitions(df)
        # df_arr = []
        # for question in df['question'].unique():
        #     df_arr.append(
        #         assign_balanced_partitions(df[df["question"] == question], "chart_type")
        #     )
        # df = pd.concat(df_arr)
  

    elif test_type == 'vlat':
        df = assign_balanced_partitions(df, "chart_type")
        swap_arr = df['partition_group'].tolist()
        i = 0
        while swap_arr[i] != 0:
            i += 1
        swap_arr[i] = 2
        df['partition_group'] = swap_arr

    elif test_type == 'calvi':
        # image_file[0] give your T or N for trick or Normal
        # swince we wwant to divide items evenly, we add trick / normal to this
        df['chart_type'] = df.apply(lambda r : r['image_file'][0] + "-" + r['chart_type'], axis=1)
        df = assign_balanced_partitions(df, ["chart_type"])
        swap_arr = df['partition_group'].tolist()


    elif test_type == 'ggr-mc':
        df = assign_balanced_partitions(df, "chart_type")
        swap_arr = df['partition_group'].tolist()
        if SPLITS == 3:
            swap_arr[SPLITS-1] = 2 # group 2 needs 1 more item
        elif SPLITS == 4:
            swap_arr[SPLITS-1] = 3
        elif SPLITS == 6:
            swap_arr[SPLITS-1] = 5
        df['partition_group'] = swap_arr

    else:
        df['chart_type'] = df['chart_type'].apply(lambda r : "-".join(r.split("-")[0:-1]))
        df = assign_balanced_partitions(df, "chart_type")



    print(test_type, df[['partition_group']].value_counts().reset_index())
    return df


def save_all_tests():
    test_dfs = []
    test_order = list(range(len(tests)))
    rng.shuffle(test_order)

    for i, test in enumerate(tests):
        test_df = pd.read_csv(f"https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/{test}/questions.csv")
        test_df = test_df.rename(columns={'graph_type': 'chart_type'})
        test_df['text_input_type'] = 'multiple_choice_question'
        test_df['test_type'] = str(test_order[i]) + "_" + test
        
        test_df = add_split_idx_df(test_df, test_type=test)
        test_dfs.append(test_df)
        
    test_dfs = pd.concat(test_dfs).reset_index(drop=True)
    print(test_dfs[['partition_group']].value_counts().reset_index())

    test_dfs = test_dfs.replace({
        "TRUE": "True",
        "FALSE": "False"
    })
    
    test_dfs = test_dfs.sort_values(by=["partition_group", "test_type"])

    return test_dfs

def save_multiple_tests():
    dfs = []
    for p in range(5):
        test_dfs = save_all_tests()
        dfs.append(test_dfs)

    dfs = pd.concat(dfs)
    dfs.to_csv("./experiments.csv")
    

save_multiple_tests()