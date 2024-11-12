import pandas as pd 
import numpy as np

rng = np.random.default_rng()
tests = [
    "brbf", #48 items
    "vlat", # 53 items
    "calvi", # 60 items
    "ggr" # 13 items
]


# def split_questions_brbf(df):
    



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
    

# def get_gcb_df():
#     gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
#     gcb_particpant_df['total_time'] = gcb_particpant_df['endTime'] - gcb_particpant_df['startTime']
#     analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
#                                     "origStudy", "origStudy_taskCategorization",
#                                     "graphType", "math_sum", "recruitmentPlatform", 'total_time']
#                                     ].dropna()
#     gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]

    
# get_gcb_df()

save_all_tests()