import pandas as pd 
import numpy as np

rng = np.random.default_rng()
tests = [
    "ggr-mc", # 13 items
    "vlat", # 53 items
    "calvi", # 60 items
    "brbf", # 48 items
    "wainer" # 32 items
]

def select_questions():
    test_dfs = []

    # randomly select
    selected_tests = rng.choice(tests, 2, replace=False)
    print(selected_tests)
    
    # for test in tests:
    #     test_df = pd.read_csv(f"https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/{test}/questions.csv")
    #     test_dfs.append(test_df)

    # sample 2 tests
    

    test_dfs = pd.concat(test_dfs)


def add_split_idx_df(orig_df, test_type):
    df = orig_df.copy().sample(frac=1, random_state=42).reset_index(drop=True)

    if test_type == 'brbf':
        df['chart_type'] = df['chart_type'].apply(lambda r : r.split("-")[0])
        df['partition_group'] = df.groupby('chart_type').cumcount()
        df['partition_group'] = df['partition_group'].apply(lambda r : (r % 3) + 1)

    elif test_type == 'wainer':
        df['partition_group'] = df.groupby('chart_type').cumcount()
        df['partition_group'] = df['partition_group'].apply(lambda r : (r % 3) + 1)

    elif test_type == 'calvi':
        df['trick'] = df.apply(lambda r : r['image_file'].startswith("T"), axis=1)
        df_trick = df[df['trick'] == 1].sample(frac=1, random_state=42).reset_index(drop=True)
        df_reg = df[df['trick'] == 0].sample(frac=1, random_state=42).reset_index(drop=True)
        df_reg['partition_group'] = list(df_reg.index % 3)
        df_trick['partition_group'] = list(df_trick.index % 3)
        df = pd.concat([df_reg, df_trick]).reset_index(drop=True)

    elif test_type == 'ggr-mc':
        # df = df.sort_values(by="chart_type").reset_index()
        df['partition_group'] = list(df.index % 3)
        swap_arr = df['partition_group'].tolist()
        swap_arr[0] = 2 # group 2 needs 1 more item
        df['partition_group'] = swap_arr

    elif test_type == 'vlat':
        # df = df.sort_values(by="chart_type").reset_index()
        df['partition_group'] = list(df.index % 3)

    print(test_type, df[['partition_group']].value_counts().reset_index())
    return df
        # groups = {key: group for key, group in df.groupby("graph_type")}
        # portions = []
        # for i in range(len(groups["a"])):
            # portion = pd.concat([groups["a"].iloc[[i]], groups["b"].iloc[[i]], groups["c"].iloc[[i]]])
            # portions.append(portion)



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
        
    pd.concat(test_dfs).sort_values(by="partition_group").to_csv("./experiments.csv")
    

save_all_tests()