import pandas as pd 
import numpy as np

rng = np.random.default_rng()
tests = [
    "mini-vlat", # 12 items
    "vlat", # 53 items
    "calvi", # 60 items
    "ggr" # 13 items
]

# combinations
tests_pairs = [
    ("mini-vlat", "ggr"), 
    ("vlat", "ggr"), 
    ("vlat", "mini-vlat"),
    ("calvi", "ggr"), 
    ("calvi", "mini-vlat"),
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

def save_all_tests():
    test_dfs = []
    for test in tests:
        test_df = pd.read_csv(f"https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/{test}/questions.csv")
        test_df['text_input_type'] = 'multiple_choice_question'
        test_df['test_type'] = test
        test_dfs.append(test_df)
        

    pd.concat(test_dfs).to_csv("./experiments.csv")
    

save_all_tests()